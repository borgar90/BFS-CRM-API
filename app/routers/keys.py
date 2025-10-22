from fastapi import APIRouter, HTTPException
from uuid import uuid4
from sqlmodel import Session, select
from ..database import engine
from ..models import APIKey, Customer
from ..auth import fernet
from pydantic import BaseModel

router = APIRouter()


class CreateKeyRequest(BaseModel):
    customer_id: int
    name: str | None = None


@router.post('/')
def create_key(req: CreateKeyRequest):
    # Validate customer exists
    with Session(engine) as session:
        customer = session.get(Customer, req.customer_id)
        if not customer:
            raise HTTPException(status_code=404, detail='Customer not found')
        key_id = uuid4().hex
        secret = uuid4().hex + uuid4().hex
        stored_secret = secret
        if fernet:
            stored_secret = fernet.encrypt(secret.encode()).decode()
        ak = APIKey(key_id=key_id, secret=stored_secret, name=req.name, customer_id=req.customer_id)
        session.add(ak)
        session.commit()
        session.refresh(ak)
        # Show secret only once
        return {'key_id': ak.key_id, 'secret': secret}


@router.post('/{key_id}/revoke')
def revoke_key(key_id: str):
    with Session(engine) as session:
        statement = session.exec(select(APIKey).where(APIKey.key_id == key_id))
        ak = statement.first()
        if not ak:
            raise HTTPException(status_code=404, detail='Key not found')
        ak.revoked = True
        session.add(ak)
        session.commit()
        return {'ok': True}
