from src.database.connection import Base, engine

# Import models so SQLAlchemy can register all tables
from src.database import models


def initialize_database():
    Base.metadata.create_all(bind=engine)
    print("Database initialized successfully!")


if __name__ == "__main__":
    initialize_database()