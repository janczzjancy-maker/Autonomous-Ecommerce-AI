
from agents import function_tool

from backend.database.db import SessionLocal
from backend.database.models import Order, Customer, Product


@function_tool
def get_order_details(order_id: int):
    """
    Retrieve order details using the order ID.
    """

    db = SessionLocal()

    try:
        order = db.query(Order).filter(
            Order.id == order_id
        ).first()

        if not order:
            return {"error": "Order not found"}

        customer = db.query(Customer).filter(
            Customer.id == order.customer_id
        ).first()

        product = db.query(Product).filter(
            Product.id == order.product_id
        ).first()

        return {
            "order_id": order.id,
            "customer_name": customer.name,
            "product_name": product.name,
            "quantity": order.quantity,
            "order_status": order.status
        }

    finally:
        db.close()
