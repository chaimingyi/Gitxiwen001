from __future__ import annotations

from uuid import uuid4

from fastapi import APIRouter

from app.models import AnswerFeedback, AnswerRequest, SessionStartRequest, SessionState


router = APIRouter()


@router.post("/start", response_model=SessionState)
async def start_session(payload: SessionStartRequest) -> SessionState:
    return SessionState(
        session_id=f"session_{uuid4().hex[:12]}",
        source_id=payload.source_id,
        current_step="main_idea",
        difficulty_level=1,
    )


@router.post("/answer", response_model=AnswerFeedback)
async def submit_answer(payload: AnswerRequest) -> AnswerFeedback:
    correct = payload.selected_option == payload.question.correct_option
    unlocked = list(payload.current_state.unlocked_node_ids)

    if correct:
        for node_id in [payload.question.id.replace("q_", "node_")]:
            if node_id not in unlocked:
                unlocked.append(node_id)
        message = "Correct. You used the source like evidence, not guesswork."
        next_step = "continue"
    else:
        message = "Not quite. Look back at the highlighted evidence, then try again."
        next_step = "retry_with_hint"

    return AnswerFeedback(
        question_id=payload.question.id,
        correct=correct,
        message_en=message,
        evidence_reference=payload.question.evidence_reference,
        unlocked_node_ids=unlocked,
        next_step=next_step,
        difficulty_adjustment=0 if correct else -1,
    )
