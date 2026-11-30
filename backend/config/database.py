from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "sqlite:///./recruitment.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False,
        "timeout": 30
    }
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def run_light_migrations():
    """
    SQLAlchemy's Base.metadata.create_all() only creates tables that don't
    exist yet -- it never ALTERs an existing table to add a new column. This
    app ships with a pre-populated recruitment.db, so newly added columns
    need to be patched in by hand here. Safe to call on every startup:
    each ALTER only runs if the column is actually missing.
    """
    from sqlalchemy import text

    migrations = {
        "applications": [
            ("screening_id", "INTEGER"),
        ],
        "candidates": [
            ("resume_filename", "TEXT"),
        ],
        "interviews": [
            ("interviewer_id", "INTEGER"),
            ("auto_scheduled", "BOOLEAN DEFAULT 0"),
            ("interview_end_time", "TIME"),
        ],
    }

    with engine.connect() as conn:
        for table, columns in migrations.items():
            existing = {
                row[1]
                for row in conn.execute(text(f"PRAGMA table_info({table})"))
            }
            for column_name, column_type in columns:
                if column_name not in existing:
                    conn.execute(
                        text(f"ALTER TABLE {table} ADD COLUMN {column_name} {column_type}")
                    )
                    conn.commit()
                    print(f"[migration] Added {table}.{column_name}")