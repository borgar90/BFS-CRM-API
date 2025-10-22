from fastapi import APIRouter, HTTPException, Depends
from typing import List
from sqlmodel import Session
from .. import crud, models
from ..database import get_session
from .. import schemas
from ..auth import api_auth_dependency

router = APIRouter(dependencies=[Depends(api_auth_dependency)])

@router.get('/', response_model=List[schemas.CustomerResponseDTO])
def list_customers():
    return crud.list_customers()

@router.get('/{customer_id}', response_model=schemas.CustomerResponseDTO)
def get_customer(customer_id: int):
    customer = crud.get_customer(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail='Customer not found')
    return customer

@router.post('/', response_model=schemas.CustomerResponseDTO)
def create_customer(data: schemas.CustomerCreateDTO):
    return crud.create_customer(data)

@router.put('/{customer_id}', response_model=schemas.CustomerResponseDTO)
def update_customer(customer_id: int, data: schemas.CustomerUpdateDTO):
    updated = crud.update_customer(customer_id, data)
    if not updated:
        raise HTTPException(status_code=404, detail='Customer not found')
    return updated

@router.delete('/{customer_id}')
def delete_customer(customer_id: int):
    ok = crud.delete_customer(customer_id)
    if not ok:
        raise HTTPException(status_code=404, detail='Customer not found')
    return {'ok': True}


# ---------- Contacts nested routes ----------
@router.get('/{customer_id}/contacts', response_model=List[schemas.ContactResponseDTO])
def list_contacts(customer_id: int):
    # ensure customer exists
    customer = crud.get_customer(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail='Customer not found')
    return crud.list_contacts_for_customer(customer_id)


@router.post('/{customer_id}/contacts', response_model=schemas.ContactResponseDTO)
def create_contact(customer_id: int, data: schemas.ContactCreateDTO):
    try:
        return crud.create_contact(customer_id, data)
    except ValueError:
        raise HTTPException(status_code=404, detail='Customer not found')


@router.get('/{customer_id}/contacts/{contact_id}', response_model=schemas.ContactResponseDTO)
def get_contact(customer_id: int, contact_id: int):
    contact = crud.get_contact(contact_id)
    if not contact or contact.customer_id != customer_id:
        raise HTTPException(status_code=404, detail='Contact not found')
    return contact


@router.put('/{customer_id}/contacts/{contact_id}', response_model=schemas.ContactResponseDTO)
def update_contact(customer_id: int, contact_id: int, data: schemas.ContactUpdateDTO):
    contact = crud.get_contact(contact_id)
    if not contact or contact.customer_id != customer_id:
        raise HTTPException(status_code=404, detail='Contact not found')
    updated = crud.update_contact(contact_id, data)
    return updated


@router.delete('/{customer_id}/contacts/{contact_id}')
def delete_contact(customer_id: int, contact_id: int):
    contact = crud.get_contact(contact_id)
    if not contact or contact.customer_id != customer_id:
        raise HTTPException(status_code=404, detail='Contact not found')
    ok = crud.delete_contact(contact_id)
    return {'ok': ok}
