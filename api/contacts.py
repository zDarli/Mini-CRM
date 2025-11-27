from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from db import get_db
import models, schemas
from services import contacts as contacts_service


router = APIRouter(prefix="/contacts", tags=["contacts"])


@router.post(
    "/",
    response_model=schemas.ContactRead,
    status_code=status.HTTP_201_CREATED,
)
def create_contact(
    data: schemas.ContactCreate,
    db: Session = Depends(get_db),
):

    # Проверяем, что источник существует
    source = db.get(models.Source, data.source_id)
    if source is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Source not found",
        )

    contact = contacts_service.create_contact(db, data)
    return contact


@router.get(
    "/",
    response_model=list[schemas.ContactRead],
)
def list_contacts(
    db: Session = Depends(get_db),
):
    """
    Простой эндпоинт для просмотра всех обращений.
    Нужен, чтобы видеть, как распределились операторы.
    """
    contacts = db.query(models.Contact).order_by(models.Contact.id).all()
    return contacts


@router.get(
    "/{contact_id}",
    response_model=schemas.ContactRead,
)
def get_contact(
    contact_id: int,
    db: Session = Depends(get_db),
):
    """
    Получить одно обращение по id.
    """
    contact = db.get(models.Contact, contact_id)
    if contact is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contact not found",
        )
    return contact
