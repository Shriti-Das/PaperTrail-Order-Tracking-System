
from backend.database import engine, Base
from backend import models


def create_database():
    print("Creating PaperTrail database...")

    Base.metadata.create_all(bind=engine)

    print("Database tables created successfully!")


if __name__ == "__main__":
    create_database()
