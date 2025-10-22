CRM API (FastAPI + SQLModel)

Quickstart (PostgreSQL)

1. Start the local PostgreSQL service (we provide a docker-compose.yml):

```powershell
docker-compose up -d
```

2. Create a Python venv and install dependencies:

```powershell
python -m venv .venv; .\.venv\Scripts\Activate; pip install -r requirements.txt
```

3. Ensure the `DATABASE_URL` environment variable is set to point at the Postgres DB used above. Example (PowerShell):

```powershell
$env:DATABASE_URL = 'postgresql+psycopg2://crm:crm_pass@127.0.0.1:5432/crm_dev'
```

4. Apply Alembic migrations (creates the schema in Postgres):

```powershell
.\.venv\Scripts\python -m alembic upgrade head
```

5. (Optional) Seed sample data:

```powershell
.\.venv\Scripts\python scripts/seed.py
```

6. Run the app with Uvicorn:

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 4000
```

7. Open http://127.0.0.1:4000/docs for the interactive API docs.

Notes

- This project is Postgres-first. SQLite is no longer supported.
- For CI, start a Postgres service in your workflow and run Alembic before test steps.
- See `scripts/manage.ps1` for convenience commands on Windows (start DB, migrate, seed, test).
