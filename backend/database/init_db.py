from backend.database.db import engine, Base
from backend.database import models


def init_database():
    Base.metadata.create_all(bind=engine)
    print("E-Commerce Database Created Successfully!")


if __name__ == "__main__":
    init_database()