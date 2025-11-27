from __future__ import annotations

from typing import List, Optional

from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select

import models


def list_leads(db: Session) -> List[models.Lead]:
    stmt = (
        select(models.Lead)
        .order_by(models.Lead.id)
    )
    result = db.execute(stmt)
    return result.scalars().all()


def get_lead_with_contacts(
    db: Session,
    lead_id: int,
) -> Optional[models.Lead]:
    stmt = (
        select(models.Lead)
        .options(selectinload(models.Lead.contacts))
        .where(models.Lead.id == lead_id)
    )
    result = db.execute(stmt)
    return result.scalars().first()
