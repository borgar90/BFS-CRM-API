import os
import hmac
import hashlib
from time import time
from typing import Optional
from fastapi import Header, HTTPException, Request
from .models import APIKey
from .database import engine
from sqlmodel import Session, select
from cryptography.fernet import Fernet, InvalidToken

# Encryption key used to encrypt API secrets at rest. Keep this secret safe.
FERNET_KEY = os.getenv('API_ENCRYPTION_KEY')
if FERNET_KEY:
    fernet = Fernet(FERNET_KEY.encode())
else:
    fernet = None
import os

# Allowed clock skew in seconds
MAX_SKEW = int(os.getenv('API_MAX_SKEW', '300'))


def compute_signature(secret: str, method: str, path: str, body_hash: str, timestamp: str) -> str:
    msg = f"{method.upper()}\n{path}\n{body_hash}\n{timestamp}".encode('utf-8')
    return hmac.new(secret.encode('utf-8'), msg, hashlib.sha256).hexdigest()


def get_api_key_record(key_id: str) -> Optional[APIKey]:
    with Session(engine) as session:
        statement = select(APIKey).where(APIKey.key_id == key_id)
        return session.exec(statement).first()


def verify_signature(key_id: str, signature: str, method: str, path: str, body_hash: str, timestamp: str) -> APIKey:
    # basic checks
    if not key_id or not signature or not timestamp:
        raise HTTPException(status_code=401, detail='Missing authentication headers')
    # check timestamp
    try:
        ts = int(timestamp)
    except Exception:
        raise HTTPException(status_code=400, detail='Invalid timestamp')
    if abs(time() - ts) > MAX_SKEW:
        raise HTTPException(status_code=401, detail='Request timestamp out of allowed window')
    # lookup key
    record = get_api_key_record(key_id)
    if not record or record.revoked:
        raise HTTPException(status_code=401, detail='Invalid API key')
    # decrypt secret if encrypted
    secret = record.secret
    if fernet:
        try:
            secret = fernet.decrypt(secret.encode()).decode()
        except InvalidToken:
            raise HTTPException(status_code=500, detail='Server secret decryption failed')
    expected = compute_signature(secret, method, path, body_hash or '', timestamp)
    # Use constant-time comparison
    if not hmac.compare_digest(expected, signature):
        raise HTTPException(status_code=401, detail='Invalid signature')
    return record


def require_api_key(x_api_key: Optional[str] = Header(None, alias='X-Api-Key'),
                    x_api_sig: Optional[str] = Header(None, alias='X-Api-Signature'),
                    x_api_ts: Optional[str] = Header(None, alias='X-Api-Timestamp')):
    # kept for backwards compatibility; prefer using api_auth_dependency
    raise NotImplementedError('use api_auth_dependency')


async def api_auth_dependency(request: Request):
    # Allow bypass in tests by setting TESTING=1 in env
    if os.getenv('TESTING') == '1':
        return None
    # extract headers
    key_id = request.headers.get('x-api-key')
    signature = request.headers.get('x-api-signature')
    timestamp = request.headers.get('x-api-timestamp')
    # compute body hash
    body = b''
    if request.method not in ('GET', 'HEAD'):
        body = await request.body()
    body_hash = hashlib.sha256(body).hexdigest() if body else ''
    # verify
    return verify_signature(key_id, signature, request.method, request.url.path, body_hash, timestamp)
