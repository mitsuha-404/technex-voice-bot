from dataclasses import dataclass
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
    answer_hi: str


# In-memory cache of active knowledge entries for fast, zero-DB-query matching
_entries_cache: list[CachedEntry] = []

# Basic per-session follow-up memory: session_id -> last matched category_id
_session_last_category: dict[str, int] = {}


def refresh_cache(db: Session) -> int:
    """Load all active knowledge entries from the database into memory."""
    global _entries_cache
    rows = db.query(KnowledgeEntry).filter(KnowledgeEntry.status == "active").all()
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
            answer_hi=row.answer_hi.strip(),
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
    user_text: str, language: str, session_id: str = "default"
) -> tuple[str | None, float, str | None]:
    """
    Find the best matching active entry above the configured threshold.
    Returns (answer_text, best_score, matched_question).
    Returns (None, best_score, None) if not found.
    """
    result = search_knowledge_result(user_text, language, session_id)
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
        "टेकनेक्स", "इवेंट", "कॉलेज", "पंजीकरण", "कोऑर्डिनेटर",
        "मेंटर", "फैकल्टी", "वर्कशॉप", "स्पॉन्सर", "प्राइज", "वेन्यू",
        "एडमिशन", "हॉस्टल", "प्लेसमेंट",
    )
    return any(word in norm for word in in_scope_words)


def search_knowledge_result(
    user_text: str, language: str, session_id: str = "default"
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

    for entry in _entries_cache:
        score = _score_entry(query_norm, query_core, entry)
        # Only use session category as a tiny tie-breaker on already-confident matches
        if last_cat_id is not None and entry.category_id == last_cat_id and score >= min_threshold:
            score = min(100.0, score + 0.5)
        scored.append((score, entry))

    scored.sort(key=lambda item: item[0], reverse=True)
    best_score, best_entry = scored[0]
    second_score = scored[1][0] if len(scored) > 1 else 0.0

    query_tokens = set(query_core.split())
    generic_tokens = {
        "technex", "svpcet", "pallotti", "vincent", "college",
        "festival", "event", "events", "information", "details",
        "टेकनेक्स", "पलोटी", "कॉलेज", "इवेंट", "इवेंट्स",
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

    answer = best_entry.answer_hi if language == "hi" else best_entry.answer_en
    if not answer:
        return SearchResult(SearchStatus.UNKNOWN_IN_SCOPE, None, round(best_score, 2), None)

    _session_last_category[session_id] = best_entry.category_id
    return SearchResult(
        SearchStatus.ANSWERED,
        answer.strip(),
        round(best_score, 2),
        best_entry.question_raw,
    )
