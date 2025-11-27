from __future__ import annotations

from typing import Optional, List

from sqlalchemy.orm import Session
from sqlalchemy import select

import models, schemas


def create_source(db: Session, data: schemas.SourceCreate) -> models.Source:
    source = models.Source(
        name=data.name,
        code=data.code,
    )
    db.add(source)
    db.commit()
    db.refresh(source)
    return source


def list_sources(db: Session) -> List[models.Source]:
    stmt = select(models.Source).order_by(models.Source.id)
    result = db.execute(stmt)
    return result.scalars().all()


def get_source(db: Session, source_id: int) -> Optional[models.Source]:
    return db.get(models.Source, source_id)


def update_source(
    db: Session,
    source_id: int,
    data: schemas.SourceUpdate,
) -> Optional[models.Source]:

    source = db.get(models.Source, source_id)
    if source is None:
        return None

    if data.name is not None:
        source.name = data.name
    if data.code is not None:
        source.code = data.code

    db.commit()
    db.refresh(source)
    return source


def set_source_weights(
    db: Session,
    source_id: int,
    data: schemas.WeightsUpdate,
) -> Optional[models.Source]:

    source = db.get(models.Source, source_id)
    if source is None:
        return None

    source.weights.clear()

    # создаём новые веса
    for item in data.items:
        weight_obj = models.SourceOperatorWeight(
            source_id=source_id,
            operator_id=item.operator_id,
            weight=item.weight,
        )
        db.add(weight_obj)

    db.commit()
    db.refresh(source)
    return source
