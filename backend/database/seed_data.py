from backend.database.db import SessionLocal
from backend.database.models import Customer, Product, Order, Payment, Delivery


def add_sample_data():
    db = SessionLocal()

    try:
        if db.query(Customer).first():
            print("Sample data already exists!")
            return

        # Customers
        customer1 = Customer(
            name="Jancy",
            email="jancy@example.com"
        )

        customer2 = Customer(
            name="Arun Kumar",
            email="arun@example.com"
        )

        # Products
        product1 = Product(
            name="Laptop",
            price=55000,
            stock=10
        )

        product2 = Product(
            name="Smartphone",
            price=25000,
            stock=20
        )

        product3 = Product(
            name="Headphones",
            price=3000,
            stock=0
        )

        db.add_all([
            customer1, customer2,
            product1, product2, product3
        ])

        db.commit()

        # Orders
        order1 = Order(
            customer_id=customer1.id,
            product_id=product1.id,
            quantity=1,
            status="Processing"
        )

        order2 = Order(
            customer_id=customer2.id,
            product_id=product2.id,
            quantity=2,
            status="Shipped"
        )

        db.add_all([order1, order2])
        db.commit()

        # Payments
        payment1 = Payment(
            order_id=order1.id,
            amount=55000,
            status="Paid"
        )

        payment2 = Payment(
            order_id=order2.id,
            amount=50000,
            status="Failed"
        )

        db.add_all([payment1, payment2])
        db.commit()

        # Deliveries
        delivery1 = Delivery(
            order_id=order1.id,
            tracking_number="TRK10025",
            status="Processing",
            estimated_delivery="2026-12-20"
        )

        delivery2 = Delivery(
            order_id=order2.id,
            tracking_number="TRK10026",
            status="In Transit",
            estimated_delivery="2026-12-18"
        )

        db.add_all([delivery1, delivery2])
        db.commit()

        print("Sample E-Commerce Data Added Successfully!")

    except Exception as e:
        db.rollback()
        print("Error:", e)

    finally:
        db.close()


if __name__ == "__main__":
    add_sample_data()