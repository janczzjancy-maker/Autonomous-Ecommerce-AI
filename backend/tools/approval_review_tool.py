
from datetime import datetime

from backend.database.db import SessionLocal
from backend.database.models import ApprovalRequest, Order


def review_approval(approval_id: int, decision: str):

    db = SessionLocal()

    try:
        approval = db.query(ApprovalRequest).filter(
            ApprovalRequest.id == approval_id
        ).first()

        if not approval:
            return {"error": "Approval request not found"}

        decision = decision.strip().lower()

        if decision not in ["approve", "reject"]:
            return {"error": "Decision must be approve or reject"}

        if approval.status != "Pending":
            return {
                "error": "This request has already been reviewed",
                "current_status": approval.status
            }

        order = db.query(Order).filter(
            Order.id == approval.order_id
        ).first()

        if not order:
            return {"error": "Related order not found"}

        if decision == "approve":
            approval.status = "Approved"

            if approval.action == "cancellation":
                order.status = "Cancelled"

            elif approval.action == "refund":
                approval.reason = (
                    (approval.reason or "") +
                    " | Approved; refund processing requires payment gateway integration."
                )

        else:
            approval.status = "Rejected"

        approval.reviewed_at = datetime.utcnow()

        db.commit()

        return {
            "approval_id": approval.id,
            "order_id": approval.order_id,
            "action": approval.action,
            "approval_status": approval.status,
            "order_status": order.status,
            "message": (
                "Approval reviewed successfully."
                if decision == "approve"
                else "Approval request rejected. No order action performed."
            )
        }

    finally:
        db.close()
