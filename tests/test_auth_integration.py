import os
import time
import hashlib
import hmac
from cryptography.fernet import Fernet
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def sign(secret: str, method: str, path: str, body: bytes = b''):
    body_hash = hashlib.sha256(body).hexdigest() if body else ''
    ts = str(int(time.time()))
    msg = f"{method.upper()}\n{path}\n{body_hash}\n{ts}".encode('utf-8')
    sig = hmac.new(secret.encode(), msg, hashlib.sha256).hexdigest()
    return ts, sig


def test_create_key_and_signed_request():
    # ensure TESTING bypass is off for this test
    os.environ['TESTING'] = '0'

    # create a customer directly in DB (customers endpoints are protected by auth)
    from app.database import engine
    from app.models import Customer
    from sqlmodel import Session
    with Session(engine) as session:
        cust = Customer(first_name='Auth', last_name='Test', email='auth@test')
        session.add(cust)
        session.commit()
        session.refresh(cust)
        cid = cust.id

    # create an API key for that customer
    resp = client.post('/keys/', json={'customer_id': cid, 'name': 'integration-test'})
    assert resp.status_code == 200
    payload = resp.json()
    key_id = payload['key_id']
    secret = payload['secret']

    # sign a GET request (no body)
    ts, sig = sign(secret, 'GET', f'/customers/{cid}')
    headers = {
        'X-Api-Key': key_id,
        'X-Api-Timestamp': ts,
        'X-Api-Signature': sig
    }
    # call protected endpoint
    resp = client.get(f'/customers/{cid}', headers=headers)
    assert resp.status_code == 200

    # cleanup - re-enable testing bypass
    os.environ['TESTING'] = '1'
