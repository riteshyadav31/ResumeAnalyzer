import sqlite3

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "sqlite:///./resume_analyzer.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def init_db() -> None:
    Base.metadata.create_all(bind=engine)

    with sqlite3.connect("resume_analyzer.db") as conn:
        tables = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='resume_analyses'"
        ).fetchone()

        if tables:
            columns = conn.execute("PRAGMA table_info(resume_analyses)").fetchall()
            column_names = [column[1] for column in columns]

            if "user_id" not in column_names:
                conn.execute("ALTER TABLE resume_analyses ADD COLUMN user_id INTEGER")

                existing_user = conn.execute(
                    "SELECT id FROM users ORDER BY id LIMIT 1"
                ).fetchone()

                if not existing_user:
                    conn.execute(
                        "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                        ("Default User", "default@example.com", "migrated-user"),
                    )
                    existing_user = conn.execute(
                        "SELECT id FROM users ORDER BY id LIMIT 1"
                    ).fetchone()

                if existing_user:
                    conn.execute(
                        "UPDATE resume_analyses SET user_id = ? WHERE user_id IS NULL",
                        (existing_user[0],),
                    )

                conn.execute("UPDATE resume_analyses SET user_id = 1 WHERE user_id IS NULL")

        conn.commit()
