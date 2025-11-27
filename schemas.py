# app/schemas.py
from __future__ import annotations

from datetime import datetime
from typing import Any, Optional, List

from pydantic import BaseModel, ConfigDict


# Операторы

class OperatorBase(BaseModel):
    name: str
    load_limit: int = 5
    is_active: bool = True


class OperatorCreate(BaseModel):
    name: str
    load_limit: int = 5


class OperatorUpdate(BaseModel):
    name: Optional[str] = None
    load_limit: Optional[int] = None
    is_active: Optional[bool] = None


class OperatorRead(OperatorBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Источники

class SourceBase(BaseModel):
    name: str
    code: str


class SourceCreate(SourceBase):
    pass


class SourceUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None


class SourceRead(SourceBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Настройки весов

class WeightItem(BaseModel):
    operator_id: int
    weight: int


class WeightsUpdate(BaseModel):
    items: List[WeightItem]


class SourceOperatorWeightRead(BaseModel):
    id: int
    source_id: int
    operator_id: int
    weight: int

    model_config = ConfigDict(from_attributes=True)


class SourceWithWeightsRead(SourceRead):
    weights: List[SourceOperatorWeightRead]


# Лиды

class LeadBase(BaseModel):
    external_id: str
    name: Optional[str] = None


class LeadCreate(LeadBase):
    pass


class LeadRead(LeadBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Обращения

class ContactCreate(BaseModel):
    external_lead_id: str
    source_id: int
    payload: Optional[dict[str, Any]] = None


class ContactBase(BaseModel):
    status: str
    payload: Optional[str] = None


class ContactRead(BaseModel):
    id: int
    lead_id: int
    source_id: int
    operator_id: Optional[int] = None
    status: str
    created_at: datetime
    closed_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class ContactWithRelationsRead(ContactRead):
    operator: Optional[OperatorRead] = None
    source: Optional[SourceRead] = None


# Лид с обращением

class ContactShortRead(BaseModel):
    id: int
    source_id: int
    operator_id: Optional[int] = None
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class LeadWithContactsRead(LeadRead):
    contacts: List[ContactShortRead]
