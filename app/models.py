from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime, timezone

class CustomerBase(SQLModel):
    first_name: str
    last_name: str
    email: str
    phone: Optional[str] = None
    company: Optional[str] = None

class Customer(CustomerBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: Optional[datetime] = None
    # Soft-delete / disable flag
    is_active: bool = True
    # When a customer is disabled/deleted
    deleted_at: Optional[datetime] = None
    # one-to-many: customer -> contacts
    contacts: List['Contact'] = Relationship(back_populates='customer')

class CustomerCreate(CustomerBase):
    pass

class CustomerUpdate(SQLModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    company: Optional[str] = None


class ContactBase(SQLModel):
    first_name: str
    last_name: str
    email: Optional[str] = None
    phone: Optional[str] = None


class Contact(ContactBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    customer_id: int = Field(foreign_key='customer.id')
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: Optional[datetime] = None
    is_active: bool = True
    deleted_at: Optional[datetime] = None
    customer: Optional[Customer] = Relationship(back_populates='contacts')


class ContactCreate(ContactBase):
    pass


class ContactUpdate(SQLModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None


class APIKey(SQLModel, table=True):
    __tablename__ = 'api_key'
    id: Optional[int] = Field(default=None, primary_key=True)
    key_id: str = Field(index=True)
    secret: str
    name: Optional[str] = None
    customer_id: int = Field(foreign_key='customer.id')
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    revoked: bool = False
    # relationship back to customer
    customer: Optional[Customer] = Relationship(back_populates=None)
