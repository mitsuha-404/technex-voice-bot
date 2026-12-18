import time
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ConversationLog
from app.services.database_search import search_knowledge_result, SearchStatus
from app.services.language import (
    FALLBACK_ANSWER,
    UNKNOWN_IN_SCOPE_ANSWER,
    sanitize_spoken_answer,
)

router = APIRouter()


class AskRequest(BaseModel):
    text: str = Field(default="", max_length=1000)
    session_id: str = Field(default="default", min_length=1, max_length=100)


class AskResponse(BaseModel):
    answer: str
    spoken_answer: str
    found: bool
    outcome: Literal["ANSWERED", "UNKNOWN_IN_SCOPE", "OUT_OF_SCOPE"]


@router.post("/ask", response_model=AskResponse)
def ask_question(payload: AskRequest, db: Session = Depends(get_db)) -> AskResponse:
    cleaned_text = payload.text.strip()
    if not cleaned_text:
        raise HTTPException(status_code=400, detail="Question text is required")

    t_start = time.perf_counter()

    # Search active database entries (strictly DB-only, no LLM).
    t_match_start = time.perf_counter()
    search_result = search_knowledge_result(
        user_text=cleaned_text,
        session_id=payload.session_id,
    )
    matched_answer = search_result.answer
    score = search_result.score
    matched_question = search_result.matched_question
    matching_ms = (time.perf_counter() - t_match_start) * 1000

    found = search_result.status == SearchStatus.ANSWERED
    if search_result.status == SearchStatus.ANSWERED:
        final_answer = matched_answer or FALLBACK_ANSWER
    elif search_result.status == SearchStatus.UNKNOWN_IN_SCOPE:
        final_answer = UNKNOWN_IN_SCOPE_ANSWER
    else:
        final_answer = FALLBACK_ANSWER

    # Log conversation safely via SQLAlchemy ORM.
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
        f"[POST /ask] outcome={search_result.status} score={score} "
        f"matched={matched_question!r} match={matching_ms:.2f}ms total={total_ms:.2f}ms"
    )

    return AskResponse(
        answer=final_answer,
        spoken_answer=sanitize_spoken_answer(final_answer),
        found=found,
        outcome=search_result.status,
    )
