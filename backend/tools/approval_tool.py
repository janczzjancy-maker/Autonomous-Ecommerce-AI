
from agents import function_tool

from backend.database.db import SessionLocal
from backend.database.models import ApprovalRequest, Order


def create_approval_request(order_id: int, action: str, reason: str):

    db = SessionLocal()

    try:
        order = db.query(Order).filter(
            Order.id == order_id
        ).first()

        if not order:
            return {"error": "Order not found"}

        action = action.strip().lower()

        if action not in ["refund", "cancellation"]:
            return {"error": "Invalid approval action"}

        approval = ApprovalRequest(
            order_id=order_id,
            action=action,
            reason=reason,
            status="Pending"
        )

        db.add(approval)
        db.commit()
        db.refresh(approval)

        return {
            "approval_id": approval.id,
            "order_id": approval.order_id,
            "action": approval.action,
            "status": approval.status,
            "message": "Human approval required. No action executed."
        }

    finally:
        db.close()


@function_tool
def request_human_approval(
    order_id: int,
    action: str,
    reason: str
):
    """Create a pending human approval request."""

    return create_approval_request(order_id, action, reason)
