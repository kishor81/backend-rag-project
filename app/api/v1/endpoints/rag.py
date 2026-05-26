from typing import List, Dict, Any
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.rag import ChatRequest, ChatResponse
from app.services.rag.retriever import retrieve_context
from app.services.rag.generator import generate_response
from app.services.memory.redis_memory import save_message, get_chat_history
from app.services.rag.booking_agent import extract_booking_details
from app.services.rag.booking_service import save_booking

router = APIRouter()

BOOKING_KEYWORDS: List[str] = ["book", "schedule", "interview"]


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
) -> ChatResponse:
    history: List[Dict[str, Any]] = get_chat_history(request.session_id)

    if any(kw in request.question.lower() for kw in BOOKING_KEYWORDS):
        booking_data: Dict[str, Any] = extract_booking_details(request.question)
        save_booking(db, booking_data)

        answer: str = (
            f"Interview booked successfully!\n\n"
            f"Name:  {booking_data.get('name')}\n"
            f"Email: {booking_data.get('email')}\n"
            f"Date:  {booking_data.get('interview_date')}\n"
            f"Time:  {booking_data.get('interview_time')}"
        )
        save_message(request.session_id, "user", request.question)
        save_message(request.session_id, "assistant", answer)
        return ChatResponse(answer=answer)

    contexts: List[str] = retrieve_context(request.question)
    context_str: str = "\n\n".join(contexts)

    answer = generate_response(
        context=context_str,
        query=request.question,
        history=history,
    )

    save_message(request.session_id, "user", request.question)
    save_message(request.session_id, "assistant", answer)

    return ChatResponse(answer=answer)