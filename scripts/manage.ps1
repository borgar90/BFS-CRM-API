param(
    [string]$cmd = 'help'
)

switch ($cmd) {
    'help' {
        Write-Host "manage.ps1 commands:`n  up-db - start docker postgres`n  down-db - stop docker postgres`n  migrate - run alembic upgrade head`n  seed - run seed script`n  test - run pytest" -ForegroundColor Green
    }
    'up-db' {
        docker-compose up -d
    }
    'down-db' {
        docker-compose down
    }
    'migrate' {
        if (-not $env:DATABASE_URL) { $env:DATABASE_URL = 'postgresql+psycopg2://crm:crm_pass@127.0.0.1:5432/crm_dev' }
        .\.venv\Scripts\python -m alembic upgrade head
    }
    'seed' {
        .\.venv\Scripts\python scripts/seed.py
    }
    'test' {
        .\.venv\Scripts\python -m pytest -q
    }
    default {
        Write-Host "Unknown command: $cmd" -ForegroundColor Red
    }
}
