# app/services/contacts.py
from __future__ import annotations

import random
from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy import select, func

import models, schemas


def get_or_create_lead(db: Session, external_id: str) -> models.Lead:
    stmt = select(models.Lead).where(models.Lead.external_id == external_id)
    lead = db.scalar(stmt)
    if lead is not None:
        return lead

    lead = models.Lead(external_id=external_id)
    db.add(lead)
    db.commit()
    db.refresh(lead)
    return lead


def get_operator_current_load(db: Session, operator_id: int) -> int:
    stmt = (
        select(func.count(models.Contact.id))
        .where(
            models.Contact.operator_id == operator_id,
            models.Contact.status == "active",
        )
    )
    return db.scalar(stmt) or 0


def get_available_operators_for_source(
    db: Session, source_id: int
) -> list[tuple[models.Operator, int]]:
    """
    Возвращает список (operator, weight) только для активных операторов,
    у которых нагрузка меньше лимита.
    """
    # сначала достаём все веса для источника
    stmt = (
        select(models.SourceOperatorWeight, models.Operator)
        .join(models.Operator, models.SourceOperatorWeight.operator_id == models.Operator.id)
        .where(models.SourceOperatorWeight.source_id == source_id)
    )
    rows = db.execute(stmt).all()

    result: list[tuple[models.Operator, int]] = []
    for weight_obj, operator in rows:
        if not operator.is_active:
            continue
        current_load = get_operator_current_load(db, operator.id)
        if current_load >= operator.load_limit:
            continue
        result.append((operator, weight_obj.weight))

    return result


def choose_operator_by_weight(
    operators_with_weights: list[tuple[models.Operator, int]]
) -> Optional[models.Operator]:
    """
    Выбирает оператора случайно, с вероятностью weight / sum(weights).
    Если список пустой — возвращает None.
    """
    if not operators_with_weights:
        return None

    total_weight = sum(w for _, w in operators_with_weights)
    if total_weight <= 0:
        return None

    r = random.uniform(0, total_weight)
    acc = 0.0
    for operator, weight in operators_with_weights:
        acc += weight
        if r <= acc:
            return operator

    # на всякий случай, если из-за округления никого не выбрали
    return operators_with_weights[-1][0]


def create_contact(
    db: Session,
    data: schemas.ContactCreate,
    assign_if_possible: bool = True,
) -> models.Contact:
    """
    Регистрирует новое обращение:
      - находит/создаёт лида
      - подбирает оператора по весам и лимитам
      - создаёт Contact

    Если подходящих операторов нет:
      - создаёт обращение с operator_id = NULL и статусом 'unassigned'.
    """

    # 1. Лид
    lead = get_or_create_lead(db, data.external_lead_id)

    # 2. Оператор
    operator: Optional[models.Operator] = None
    status = "active"

    if assign_if_possible:
        candidates = get_available_operators_for_source(db, data.source_id)
        operator = choose_operator_by_weight(candidates)

    if operator is None:
        # стратегия: создаём обращение без оператора
        status = "unassigned"

    # payload у нас в модели str|None, а в схеме dict|None.
    payload_str: Optional[str] = None
    if data.payload is not None:
        payload_str = str(data.payload)

    contact = models.Contact(
        lead_id=lead.id,
        source_id=data.source_id,
        operator_id=operator.id if operator else None,
        status=status,
        payload=payload_str,
    )
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact
