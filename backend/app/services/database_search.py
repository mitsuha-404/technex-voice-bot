from dataclasses import dataclass
from datetime import datetime, date, timedelta, timezone
from rapidfuzz import fuzz
from sqlalchemy.orm import Session

from app.config import settings
from app.models import KnowledgeEntry
from app.services.question_processor import (
    extract_core_text,
    is_clearly_out_of_context,
    normalize_text,
    strip_supported_mixed_clause,
)


class SearchStatus:
    ANSWERED = "ANSWERED"
    UNKNOWN_IN_SCOPE = "UNKNOWN_IN_SCOPE"
    OUT_OF_SCOPE = "OUT_OF_SCOPE"


@dataclass(frozen=True)
class CachedEntry:
    id: int
    category_id: int
    question_raw: str
    question_norm: str
    question_core: str
    keywords_norm: list[str]
    keywords_core: list[str]
    answer_en: str


# In-memory cache of active knowledge entries for fast, zero-DB-query matching
_entries_cache: list[CachedEntry] = []

# Basic per-session follow-up memory: session_id -> last matched category_id
_session_last_category: dict[str, int] = {}


def refresh_cache(db: Session) -> int:
    """Load all active knowledge entries from the database into memory."""
    global _entries_cache
    rows = (
        db.query(
            KnowledgeEntry.id,
            KnowledgeEntry.category_id,
            KnowledgeEntry.question,
            KnowledgeEntry.answer_en,
            KnowledgeEntry.keywords,
        )
        .filter(KnowledgeEntry.status == "active")
        .all()
    )
    _entries_cache = [
        CachedEntry(
            id=row.id,
            category_id=row.category_id,
            question_raw=row.question,
            question_norm=normalize_text(row.question),
            question_core=extract_core_text(row.question),
            keywords_norm=[
                normalize_text(kw)
                for kw in row.keywords.split(",")
                if normalize_text(kw)
            ],
            keywords_core=[
                extract_core_text(kw)
                for kw in row.keywords.split(",")
                if extract_core_text(kw)
            ],
            answer_en=row.answer_en.strip(),
        )
        for row in rows
    ]
    return len(_entries_cache)


def _score_keyword_list(query_str: str, keywords: list[str], is_norm: bool) -> float:
    """Score query tokens against a list of normalized or core keyword phrases."""
    best = 0.0
    query_tokens = set(query_str.split())
    if not query_tokens:
        return 0.0

    for kw in keywords:
        kw_tokens = set(kw.split())
        if not kw_tokens:
            continue

        # Exact phrase match (only short-circuit on full normalized phrase, not stripped core)
        if is_norm and query_str == kw:
            return 100.0
        if not is_norm and query_str == kw:
            best = max(best, 98.5)
            continue

        # Multi-word keyword phrase contained in query -> specificity-weighted strong match
        if len(kw_tokens) >= 2 and kw_tokens.issubset(query_tokens):
            coverage = len(kw_tokens) / max(len(query_tokens), 1)
            bonus = min(8.5, len(kw_tokens) * 1.5 + coverage * 4.0)
            best = max(best, 90.0 + bonus)
            continue

        if is_norm:
            # For normalized keywords (with question words), only reward exact/multi-word subset matches
            continue

        # Single-word core keyword contained in query
        if len(kw_tokens) == 1 and kw_tokens.issubset(query_tokens):
            single_score = 92.0 if len(query_tokens) <= 2 else 82.0
            best = max(best, single_score)
            continue

        # Partial token overlap (penalize missing keyword tokens so specific entries don't beat overview)
        overlap_ratio = len(kw_tokens & query_tokens) / len(kw_tokens)
        kw_score = fuzz.token_sort_ratio(query_str, kw)
        if overlap_ratio >= 0.5:
            kw_score = max(kw_score, min(84.0, fuzz.token_sort_ratio(query_str, kw) * 0.85 + overlap_ratio * 15))
        if len(query_str) >= len(kw) and len(kw) >= 5:
            kw_score = max(kw_score, fuzz.partial_ratio(query_str, kw) * 0.85)

        best = max(best, kw_score)

    return best


def _score_entry(query_norm: str, query_core: str, entry: CachedEntry) -> float:
    """Compute the best fuzzy/keyword match score (0-100) for one entry."""
    if not query_norm:
        return 0.0

    # 1. Compare against stored question (full normalized + core tokens)
    q_full_score = fuzz.token_sort_ratio(query_norm, entry.question_norm)
    q_core_score = fuzz.token_sort_ratio(query_core, entry.question_core) if query_core else 0.0

    # 2. Compare against normalized keywords (preserves who/where/when/how many) and core keywords
    kw_norm_score = _score_keyword_list(query_norm, entry.keywords_norm, is_norm=True)
    kw_core_score = _score_keyword_list(query_core, entry.keywords_core, is_norm=False)

    return max(q_full_score, q_core_score, kw_norm_score, kw_core_score)


def search_knowledge(
    user_text: str, session_id: str = "default"
) -> tuple[str | None, float, str | None]:
    """
    Find the best matching active entry above the configured threshold.
    Returns (answer_text, best_score, matched_question).
    Returns (None, best_score, None) if not found.
    """
    result = search_knowledge_result(user_text, session_id)
    if result.status != SearchStatus.ANSWERED:
        return None, result.score, None
    return result.answer, result.score, result.matched_question


@dataclass(frozen=True)
class SearchResult:
    status: str
    answer: str | None
    score: float
    matched_question: str | None


def _is_in_scope(text: str) -> bool:
    norm = normalize_text(text)
    in_scope_words = (
        "technex", "svpcet", "pallotti", "college", "event", "events",
        "festival", "coordinator", "mentor", "faculty", "registration",
        "workshop", "workshops", "sponsor", "sponsors", "prize", "prizes",
        "venue", "schedule", "timings", "certificate", "certificates", "rules",
        "rulebook", "canteen", "food", "parking", "accommodation",
        "admission", "hostel", "placement", "course",
    )
    return any(word in norm for word in in_scope_words)




def _with_live_event_status(user_text: str, matched_question: str, answer: str) -> str:
    """Append date-aware event status only when the user asks about timing or status."""
    query = normalize_text(user_text)
    context = normalize_text(f"{user_text} {matched_question} {answer}")

    status_terms = (
        "when", "date", "status", "happening", "ongoing", "started",
        "start", "over", "finished", "completed", "today",
        "currently", "right now", "scheduled", "taking place",
    )
    if not any(term in query for term in status_terms):
        return answer

    india_timezone = timezone(timedelta(hours=5, minutes=30))
    now = datetime.now(india_timezone)
    today = now.date()
    festival_start = date(2026, 12, 19)
    festival_end = date(2026, 12, 20)

    status = None

    if "apex" in context and "ctf" in context:
        round_two_start = datetime(2026, 12, 19, 11, 0, tzinfo=now.tzinfo)
        round_two_end = datetime(2026, 12, 20, 11, 0, tzinfo=now.tzinfo)
        if now < round_two_start:
            status = "APEX CTF Round 1 (9-10 December) is completed. Round 2 is scheduled to begin on 19 December at 11:00 AM."
        elif now < round_two_end:
            status = "APEX CTF Round 2 is currently scheduled to be underway. It runs from 19 December at 11:00 AM to 20 December at 11:00 AM."
        else:
            status = "APEX CTF Round 1 and Round 2 have both concluded."

    elif "coastal clash" in context:
        if today < date(2026, 12, 18):
            status = "Coastal Clash 3.0 is scheduled for 18-19 December 2026."
        elif today <= date(2026, 12, 19):
            status = "Coastal Clash 3.0 is scheduled across 18-19 December; 19 December is its final scheduled day."
        else:
            status = "Coastal Clash 3.0 has concluded; it was scheduled for 18-19 December."

    elif "envision" in context:
        status = "Envision Round 1 has been completed."

    elif "technex" in context or "festival" in context:
        if today < festival_start:
            status = "TECHNEX 2026 is scheduled for 19-20 December 2026 and has not started yet."
        elif today == festival_start:
            status = "TECHNEX 2026 is on Day 1 today, 19 December 2026."
        elif today == festival_end:
            status = "TECHNEX 2026 is on Day 2 today, 20 December 2026."
        else:
            status = "TECHNEX 2026 concluded after its scheduled dates of 19-20 December 2026."

    if not status or status.lower() in answer.lower():
        return answer

    return f"{answer.strip()}\n\nCurrent status: {status}"


def search_knowledge_result(
    user_text: str, session_id: str = "default"
) -> SearchResult:
    """Classify and match a query while preserving the database-only answer boundary."""
    if not _entries_cache:
        return SearchResult(SearchStatus.OUT_OF_SCOPE, None, 0.0, None)

    supported_text = strip_supported_mixed_clause(user_text)
    if is_clearly_out_of_context(supported_text):
        return SearchResult(SearchStatus.OUT_OF_SCOPE, None, 0.0, None)

    query_norm = normalize_text(supported_text)
    query_core = extract_core_text(supported_text)
    last_cat_id = _session_last_category.get(session_id)
    min_threshold = max(settings.match_threshold, 82.0)

    scored: list[tuple[float, CachedEntry]] = []

    intent_groups = {
        "when": {"when", "date", "dates", "schedule", "scheduled", "timing", "timings"},
        "where": {"where", "venue", "location", "address", "campus"},
        "who": {"who", "coordinator", "coordinators", "mentor", "mentors", "faculty", "team"},
        "what": {"what", "about", "information", "details"},
    }

    query_tokens = set(query_norm.split())

    for entry in _entries_cache:
        score = _score_entry(query_norm, query_core, entry)
        entry_question_tokens = set(entry.question_norm.split())

        for intent, related_terms in intent_groups.items():
            if intent in query_tokens:
                if entry_question_tokens & related_terms:
                    score = min(100.0, score + 8.0)
                else:
                    score = max(0.0, score - 8.0)
                break

        if last_cat_id is not None and entry.category_id == last_cat_id and score >= min_threshold:
            score = min(100.0, score + 0.5)

        scored.append((score, entry))


    # Prevent TECHQUEST entries from matching general TECHNEX questions.
    query_has_technex = "technex" in query_tokens
    query_has_techquest = "techquest" in query_tokens

    if query_has_technex and not query_has_techquest:
        scored = [
            (score, entry)
            for score, entry in scored
            if "techquest" not in entry.question_norm
            and not any("techquest" in kw for kw in entry.keywords_norm)
        ]

    # General TECHNEX coordinator questions should match the overall lead team.
    asks_general_technex_coordinators = (
        query_has_technex
        and not query_has_techquest
        and bool({"coordinator", "coordinators"} & query_tokens)
        and not bool({"faculty", "mentor", "mentors"} & query_tokens)
    )

    if asks_general_technex_coordinators:
        overall_entries = [
            (score, entry)
            for score, entry in scored
            if "technex" in entry.question_norm
            and (
                "overall" in entry.question_norm
                or "core team" in entry.question_norm
                or "lead team" in entry.question_norm
            )
        ]

        if overall_entries:
            scored = overall_entries

    scored.sort(key=lambda item: item[0], reverse=True)
    best_score, best_entry = scored[0]
    second_score = scored[1][0] if len(scored) > 1 else 0.0

    query_tokens = set(query_core.split())
    generic_tokens = {
        "technex", "svpcet", "pallotti", "vincent", "college",
        "festival", "event", "events", "information", "details",

    }
    specific_query_tokens = query_tokens - generic_tokens
    entry_tokens = set(best_entry.question_core.split())
    for kw in best_entry.keywords_core:
        entry_tokens.update(kw.split())
    has_specific_overlap = bool(
        specific_query_tokens and
        (specific_query_tokens & entry_tokens)
    )
    if specific_query_tokens and not has_specific_overlap:
        status = SearchStatus.UNKNOWN_IN_SCOPE if _is_in_scope(supported_text) else SearchStatus.OUT_OF_SCOPE
        return SearchResult(status, None, round(best_score, 2), None)

    if best_score < min_threshold:
        status = SearchStatus.UNKNOWN_IN_SCOPE if _is_in_scope(supported_text) else SearchStatus.OUT_OF_SCOPE
        return SearchResult(status, None, round(best_score, 2), None)

    # Reject ambiguous low-margin guesses between two distinct entries
    if best_score < 88.0 and abs(best_score - second_score) < 2.0:
        status = SearchStatus.UNKNOWN_IN_SCOPE if _is_in_scope(supported_text) else SearchStatus.OUT_OF_SCOPE
        return SearchResult(status, None, round(best_score, 2), None)

    answer = best_entry.answer_en
    answer = _with_live_event_status(user_text, best_entry.question_raw, answer)
    if not answer:
        return SearchResult(SearchStatus.UNKNOWN_IN_SCOPE, None, round(best_score, 2), None)

    _session_last_category[session_id] = best_entry.category_id
    return SearchResult(
        SearchStatus.ANSWERED,
        answer.strip(),
        round(best_score, 2),
        best_entry.question_raw,
    )
