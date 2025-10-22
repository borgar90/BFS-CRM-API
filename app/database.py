from sqlmodel import SQLModel, create_engine, Session
import os
import sys

# Require DATABASE_URL to be set and default to a Postgres connection for new setups.
# Example: postgresql+psycopg2://user:pass@host:5432/dbname
DATABASE_URL = os.getenv('DATABASE_URL')
if not DATABASE_URL:
    # Provide a helpful message and exit to avoid accidentally falling back to SQLite.
    sys.exit(
        "Environment variable DATABASE_URL is not set.\n"
        "Please set it to a PostgreSQL URL, e.g. 'postgresql+psycopg2://user:pass@127.0.0.1:5432/dbname'"
    )

if DATABASE_URL.startswith('sqlite'):
    sys.exit(
        "SQLite URLs are no longer supported. Set DATABASE_URL to a PostgreSQL URL to continue."
    )

engine = create_engine(DATABASE_URL, echo=False)

def init_db():
    # import models so SQLModel registers table metadata (Alembic should manage migrations)
    from . import models  # noqa: F401


def get_session():
    with Session(engine) as session:
        yield session
