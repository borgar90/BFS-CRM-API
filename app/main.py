from fastapi import FastAPI
from .routers import customers, keys
from .database import init_db

app = FastAPI(title='CRM API')

# Ensure tables exist at import time (helps tests and one-off scripts)
init_db()

app.include_router(customers.router, prefix='/customers', tags=['customers'])
app.include_router(keys.router, prefix='/keys', tags=['keys'])

@app.on_event('startup')
def on_startup():
    # startup also ensures DB is initialized
    init_db()

@app.get('/')
def root():
    return {'service': 'CRM API', 'status': 'ok'}
