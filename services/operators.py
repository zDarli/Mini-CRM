from __future__ import annotations

from typing import Optional, List

from sqlalchemy.orm import Session
from sqlalchemy import select

import models, schemas


def create_operator(db: Session, data: schemas.OperatorCreate) -> models.Operator:
    """
    Создать нового оператора.
    """
    operator = models.Operator(
        name=data.name,
        load_limit=data.load_limit,
        is_active=True,  # по умолчанию активен
    )
    db.add(operator)
    db.commit()
    db.refresh(operator)
    return operator


def list_operators(db: Session) -> List[models.Operator]:
    """
    Получить список всех операторов.
    """
    stmt = select(models.Operator).order_by(models.Operator.id)
    result = db.execute(stmt)
    return result.scalars().all()


def get_operator(db: Session, operator_id: int) -> Optional[models.Operator]:
    """
    Получить оператора по id или None, если не найден.
    """
    return db.get(models.Operator, operator_id)


def update_operator(
    db: Session,
    operator_id: int,
    data: schemas.OperatorUpdate,
) -> Optional[models.Operator]:
    """
    Частично обновить оператора (name, load_limit, is_active).
    Возвращает обновлённого оператора или None, если не найден.
    """
    operator = db.get(models.Operator, operator_id)
    if operator is None:
        return None

    # меняем только те поля, которые явно переданы (не None)
    if data.name is not None:
        operator.name = data.name
    if data.load_limit is not None:
        operator.load_limit = data.load_limit
    if data.is_active is not None:
        operator.is_active = data.is_active

    db.commit()
    db.refresh(operator)
    return operator
