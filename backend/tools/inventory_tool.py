
from agents import function_tool

from backend.database.db import SessionLocal
from backend.database.models import Product


@function_tool
def check_inventory(product_name: str):
    """
    Check product stock and availability in the database.
    """

    db = SessionLocal()

    try:
        product = db.query(Product).filter(
            Product.name.ilike(product_name)
        ).first()

        if not product:
            return {"error": "Product not found"}

        return {
            "product_id": product.id,
            "product_name": product.name,
            "price": product.price,
            "available_stock": product.stock,
            "availability": (
                "Available" if product.stock > 0
                else "Out of Stock"
            )
        }

    finally:
        db.close()
