import time
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ConversationLog
from app.services.database_search import search_knowledge_result, SearchStatus
from app.services.language import (
    FALLBACK_ANSWERS,
    UNKNOWN_IN_SCOPE_ANSWERS,
    LanguageCode,
    detect_language,
)

router = APIRouter()


class AskRequest(BaseModel):
    text: str = Field(default="", max_length=1000)
    language: str = Field(default="en", max_length=20)
    session_id: str = Field(default="default", min_length=1, max_length=100)


class AskResponse(BaseModel):
    answer: str
    language: LanguageCode
    found: bool
    outcome: Literal["ANSWERED", "UNKNOWN_IN_SCOPE", "OUT_OF_SCOPE"]


@router.post("/ask", response_model=AskResponse)
def ask_question(payload: AskRequest, db: Session = Depends(get_db)) -> AskResponse:
    cleaned_text = payload.text.strip()
    if not cleaned_text:
        raise HTTPException(status_code=400, detail="Question text is required")

    normalized_language = payload.language.strip().lower()
    if normalized_language in {"hi", "hindi", "hinglish"}:
        requested_language = "hi"
    else:
        requested_language = "en"

    t_start = time.perf_counter()

    # 1. Detect output language (Devanagari script -> Hindi, otherwise requested language)
    lang = detect_language(cleaned_text, requested_language)

    # 2. Search active database entries (strictly DB-only, no LLM)
    t_match_start = time.perf_counter()
    search_result = search_knowledge_result(
        user_text=cleaned_text,
        language=lang,
        session_id=payload.session_id,
    )
    matched_answer = search_result.answer
    score = search_result.score
    matched_question = search_result.matched_question
    matching_ms = (time.perf_counter() - t_match_start) * 1000

    found = search_result.status == SearchStatus.ANSWERED
    if search_result.status == SearchStatus.ANSWERED:
        final_answer = matched_answer or FALLBACK_ANSWERS[lang]
    elif search_result.status == SearchStatus.UNKNOWN_IN_SCOPE:
        final_answer = UNKNOWN_IN_SCOPE_ANSWERS[lang]
    else:
        final_answer = FALLBACK_ANSWERS[lang]

    # 3. Log conversation safely via SQLAlchemy ORM
    log_row = ConversationLog(
        session_id=payload.session_id,
        question=payload.text,
        answer=final_answer,
        found=found,
    )
    db.add(log_row)
    db.commit()

    total_ms = (time.perf_counter() - t_start) * 1000
    print(
        f"[POST /ask] lang={lang} outcome={search_result.status} score={score} "
        f"matched={matched_question!r} match={matching_ms:.2f}ms total={total_ms:.2f}ms"
    )

    return AskResponse(
        answer=final_answer,
        language=lang,
        found=found,
        outcome=search_result.status,
    )
