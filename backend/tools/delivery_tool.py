
from agents import function_tool

from backend.database.db import SessionLocal
from backend.database.models import Delivery


@function_tool
def track_delivery(order_id: int):
    """
    Retrieve shipment tracking information for an order.
    """

    db = SessionLocal()

    try:
        delivery = db.query(Delivery).filter(
            Delivery.order_id == order_id
        ).first()

        if not delivery:
            return {"error": "Delivery record not found"}

        return {
            "order_id": delivery.order_id,
            "tracking_number": delivery.tracking_number,
            "delivery_status": delivery.status,
            "estimated_delivery": delivery.estimated_delivery
        }

    finally:
        db.close()
