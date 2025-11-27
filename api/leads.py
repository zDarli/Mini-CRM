from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from db import get_db
import schemas
from services import leads as leads_service

router = APIRouter(
    prefix="/leads",
    tags=["leads"],
)


@router.get(
    "/",
    response_model=List[schemas.LeadRead],
)
def list_leads(
    db: Session = Depends(get_db),
):
    leads = leads_service.list_leads(db)
    return leads


@router.get(
    "/{lead_id}",
    response_model=schemas.LeadWithContactsRead,
)
def get_lead(
    lead_id: int,
    db: Session = Depends(get_db),
):
    lead = leads_service.get_lead_with_contacts(db, lead_id)
    if lead is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found",
        )
    return lead
