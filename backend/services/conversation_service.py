
from backend.database.db import SessionLocal
from backend.database.models import ConversationMessage


def save_message(
    session_id: str,
    role: str,
    message: str,
    order_id: int = None
):
    """Save a customer or AI message to conversation history."""

    db = SessionLocal()

    try:
        conversation = ConversationMessage(
            session_id=session_id,
            order_id=order_id,
            role=role,
            message=message
        )

        db.add(conversation)
        db.commit()
        db.refresh(conversation)

        return {
            "message_id": conversation.id,
            "session_id": conversation.session_id,
            "role": conversation.role,
            "status": "Saved"
        }

    finally:
        db.close()


def get_conversation_history(session_id: str):
    """Retrieve all messages from a conversation session."""

    db = SessionLocal()

    try:
        messages = (
            db.query(ConversationMessage)
            .filter(
                ConversationMessage.session_id == session_id
            )
            .order_by(ConversationMessage.timestamp.asc())
            .all()
        )

        return [
            {
                "message_id": item.id,
                "session_id": item.session_id,
                "order_id": item.order_id,
                "role": item.role,
                "message": item.message,
                "timestamp": item.timestamp.isoformat()
            }
            for item in messages
        ]

    finally:
        db.close()
