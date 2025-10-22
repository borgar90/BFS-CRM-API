from sqlmodel import select
from sqlmodel import Session
from sqlalchemy.orm import selectinload
from .models import Customer, CustomerCreate, CustomerUpdate, Contact, ContactCreate, ContactUpdate
from .schemas import CustomerCreateDTO, CustomerUpdateDTO, ContactCreateDTO, ContactUpdateDTO
from .database import engine
from typing import List, Optional
from datetime import datetime, timezone

def create_customer(data: CustomerCreateDTO) -> Customer:
    with Session(engine) as session:
        # Map DTO to DB create schema
        db_data = CustomerCreate(**data.dict())
        customer = Customer.from_orm(db_data)
        customer.updated_at = datetime.now(timezone.utc)
        session.add(customer)
        session.commit()
        session.refresh(customer)
        # Ensure contacts relationship exists (avoid detached lazy-load during serialization)
        customer.contacts = []
        return customer

def get_customer(customer_id: int) -> Optional[Customer]:
    with Session(engine) as session:
        statement = select(Customer).where(Customer.id == customer_id).options(selectinload(Customer.contacts))
        result = session.exec(statement).first()
        return result

def list_customers() -> List[Customer]:
    with Session(engine) as session:
        statement = select(Customer).options(selectinload(Customer.contacts))
        return session.exec(statement).all()


### Contacts CRUD ###

def create_contact(customer_id: int, data: ContactCreateDTO) -> Contact:
    with Session(engine) as session:
        # ensure parent exists
        customer = session.get(Customer, customer_id)
        if not customer:
            raise ValueError('Customer not found')
        # Build Contact directly so we can set customer_id before validation
        contact = Contact(**data.dict(), customer_id=customer_id)
        contact.updated_at = datetime.now(timezone.utc)
        session.add(contact)
        session.commit()
        session.refresh(contact)
        return contact


def get_contact(contact_id: int) -> Optional[Contact]:
    with Session(engine) as session:
        return session.get(Contact, contact_id)


def list_contacts_for_customer(customer_id: int) -> List[Contact]:
    with Session(engine) as session:
        statement = select(Contact).where(Contact.customer_id == customer_id)
        return session.exec(statement).all()


def update_contact(contact_id: int, data: ContactUpdateDTO) -> Optional[Contact]:
    with Session(engine) as session:
        contact = session.get(Contact, contact_id)
        if not contact:
            return None
        contact_data = data.dict(exclude_unset=True)
        for key, value in contact_data.items():
            setattr(contact, key, value)
        contact.updated_at = datetime.now(timezone.utc)
        session.add(contact)
        session.commit()
        session.refresh(contact)
        return contact


def delete_contact(contact_id: int) -> bool:
    with Session(engine) as session:
        contact = session.get(Contact, contact_id)
        if not contact:
            return False
        contact.is_active = False
        contact.deleted_at = datetime.now(timezone.utc)
        contact.first_name = ''
        contact.last_name = ''
        contact.email = f'deleted+{contact_id}@redacted.local'
        contact.phone = None
        contact.updated_at = datetime.now(timezone.utc)
        session.add(contact)
        session.commit()
        session.refresh(contact)
        return True

def update_customer(customer_id: int, data: CustomerUpdateDTO) -> Optional[Customer]:
    with Session(engine) as session:
        customer = session.get(Customer, customer_id)
        if not customer:
            return None
        customer_data = data.dict(exclude_unset=True)
        for key, value in customer_data.items():
            setattr(customer, key, value)
        customer.updated_at = datetime.now(timezone.utc)
        session.add(customer)
        session.commit()
        session.refresh(customer)
        # Ensure contacts relationship is present for response
        if not hasattr(customer, 'contacts') or customer.contacts is None:
            customer.contacts = []
        return customer

def delete_customer(customer_id: int) -> bool:
    """Soft-delete a customer: mark inactive, set deleted_at, and neutralize sensitive fields.

    Neutralization follows a policy to remove PII fields while keeping a disabled record.
    """
    with Session(engine) as session:
        customer = session.get(Customer, customer_id)
        if not customer:
            return False
        # Soft-disable
        customer.is_active = False
        customer.deleted_at = datetime.now(timezone.utc)
        # Neutralize sensitive fields per data-retention/privacy requirements
        customer.first_name = ''
        customer.last_name = ''
        customer.email = f'deleted+{customer_id}@redacted.local'
        customer.phone = None
        customer.company = None
        customer.updated_at = datetime.now(timezone.utc)
        session.add(customer)
        session.commit()
        session.refresh(customer)
        return True
