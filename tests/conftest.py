import os
import subprocess
import time
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text


@pytest.fixture(scope='session')
def database_url():
    # Use environment DATABASE_URL if provided, otherwise default to the local docker-compose settings
    url = os.getenv('DATABASE_URL', 'postgresql+psycopg2://crm:crm_pass@127.0.0.1:5432/crm_dev')
    os.environ['DATABASE_URL'] = url
    # mark testing so auth dependency can bypass during unit tests
    os.environ['TESTING'] = '1'
    # generate a Fernet key for encrypting API secrets during tests
    from cryptography.fernet import Fernet
    os.environ['API_ENCRYPTION_KEY'] = Fernet.generate_key().decode()
    # Ensure the DB is up (docker-compose up -d should be called by dev or CI)
    # Run alembic migrations to ensure schema exists
    subprocess.check_call([r".venv\Scripts\python", "-m", "alembic", "upgrade", "head"])
    # small wait to ensure DB is ready
    time.sleep(0.2)
    return url


@pytest.fixture(scope='session')
def client(database_url):
    """Create a TestClient that talks to the app configured for Postgres.

    The session fixture runs migrations once. Tests should clean up after themselves if needed.
    """
    # Import here so app reads DATABASE_URL from the env we just set
    from app.main import app
    client = TestClient(app)

    # Optionally truncate the customer table to ensure a clean slate between test sessions
    # Using SQLAlchemy core via SQLModel's engine
    from app.database import engine
    with engine.begin() as conn:
        # Use exec_driver_sql/text to execute a raw SQL string on modern SQLAlchemy
        conn.exec_driver_sql("TRUNCATE TABLE customer RESTART IDENTITY CASCADE;")

    yield client
