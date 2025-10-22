import os
import sys
from logging.config import fileConfig
from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context

# allow importing app
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# this is the Alembic Config object, which provides access to the values within the .ini file
config = context.config
fileConfig(config.config_file_name)

# interpret the config file for Python logging.
# add your model's MetaData object here for 'autogenerate' support
from sqlmodel import SQLModel
import app.models as models  # noqa: F401

database_url = os.getenv('DATABASE_URL')
if not database_url:
    raise RuntimeError(
        "DATABASE_URL environment variable is required and must point to a PostgreSQL database."
    )
if database_url.startswith('sqlite'):
    raise RuntimeError('SQLite is no longer supported; set DATABASE_URL to a PostgreSQL URL')

config.set_main_option('sqlalchemy.url', database_url)

target_metadata = SQLModel.metadata


def run_migrations_offline():
    context.configure(url=database_url, target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix='sqlalchemy.',
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
