from typing import Optional
from pydantic import BaseModel, EmailStr, Field, validator
import re
from datetime import datetime
from zoneinfo import ZoneInfo
from typing import List


class CustomerCreateDTO(BaseModel):
    first_name: str = Field(..., min_length=1)
    last_name: str = Field(..., min_length=1)
    email: EmailStr
    phone: Optional[str] = Field(None, min_length=3)

    @validator('phone')
    def validate_norwegian_phone(cls, v):
        if v is None:
            return v
        # Accept local 8-digit numbers or international +47 followed by 8 digits
        if re.fullmatch(r"\+47\d{8}", v) or re.fullmatch(r"\d{8}", v):
            return v
        raise ValueError('phone must be Norwegian format: 8 digits or +47XXXXXXXX')
    company: Optional[str] = None


class CustomerUpdateDTO(BaseModel):
    first_name: Optional[str] = Field(None, min_length=1)
    last_name: Optional[str] = Field(None, min_length=1)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, min_length=3)

    @validator('phone')
    def validate_norwegian_phone_update(cls, v):
        if v is None:
            return v
        if re.fullmatch(r"\+47\d{8}", v) or re.fullmatch(r"\d{8}", v):
            return v
        raise ValueError('phone must be Norwegian format: 8 digits or +47XXXXXXXX')
    company: Optional[str] = None


class CustomerResponseDTO(BaseModel):
    id: int
    first_name: Optional[str]
    last_name: Optional[str]
    email: Optional[str]
    phone: Optional[str]
    company: Optional[str]
    contacts: List['ContactResponseDTO'] = []
    created_at: datetime
    updated_at: Optional[datetime]
    is_active: bool
    deleted_at: Optional[datetime]

    class Config:
        orm_mode = True

    @validator('created_at', 'updated_at', 'deleted_at', pre=True, always=True)
    def to_oslo_timezone(cls, v):
        if v is None:
            return v
        # assume v is timezone-aware UTC in DB; convert to Europe/Oslo for display
        try:
            if v.tzinfo is None:
                v = v.replace(tzinfo=ZoneInfo('UTC'))
            return v.astimezone(ZoneInfo('Europe/Oslo'))
        except Exception:
            return v


class ContactCreateDTO(BaseModel):
    first_name: str = Field(..., min_length=1)
    last_name: str = Field(..., min_length=1)
    email: Optional[EmailStr] = None
    phone: Optional[str] = None


class ContactUpdateDTO(BaseModel):
    first_name: Optional[str] = Field(None, min_length=1)
    last_name: Optional[str] = Field(None, min_length=1)
    email: Optional[EmailStr] = None
    phone: Optional[str] = None


class ContactResponseDTO(BaseModel):
    id: int
    customer_id: int
    first_name: str
    last_name: str
    email: Optional[str]
    phone: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]
    is_active: bool
    deleted_at: Optional[datetime]

    class Config:
        orm_mode = True

    @validator('created_at', 'updated_at', 'deleted_at', pre=True, always=True)
    def to_oslo_timezone_contact(cls, v):
        if v is None:
            return v
        try:
            if v.tzinfo is None:
                v = v.replace(tzinfo=ZoneInfo('UTC'))
            return v.astimezone(ZoneInfo('Europe/Oslo'))
        except Exception:
            return v


# Allow forward refs
CustomerResponseDTO.update_forward_refs()
ContactResponseDTO.update_forward_refs()
