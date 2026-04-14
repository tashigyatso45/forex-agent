"""Create all tables and ensure pgvector extension is present. Safe to run multiple times."""
from sqlalchemy import text
from src.storage.db import engine, Base
from src.storage import models  # noqa: F401


def main():
    with engine.connect() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.commit()
    Base.metadata.create_all(engine)
    print("database initialized — all tables and vector extension ready")


if __name__ == "__main__":
    main()
