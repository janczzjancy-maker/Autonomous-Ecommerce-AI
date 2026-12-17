
from agents import function_tool

from backend.database.db import SessionLocal
from backend.database.models import Payment


@function_tool
def verify_payment(order_id: int):
    """
    Verify the payment status of an e-commerce order.
    All payment amounts are stored in Indian Rupees (INR).
    """

    db = SessionLocal()

    try:
        payment = db.query(Payment).filter(
            Payment.order_id == order_id
        ).first()

        if not payment:
            return {"error": "Payment record not found"}

        return {
            "payment_id": payment.id,
            "order_id": payment.order_id,
            "amount": payment.amount,
            "currency": "INR",
            "payment_status": payment.status,
            "verified": payment.status.lower() == "paid"
        }

    finally:
        db.close()
