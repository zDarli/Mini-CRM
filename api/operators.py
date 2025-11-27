from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from db import get_db
import schemas
from services import operators as operators_service

router = APIRouter(
    prefix="/operators",
    tags=["operators"],
)


@router.post(
    "/",
    response_model=schemas.OperatorRead,
    status_code=status.HTTP_201_CREATED,
)
def create_operator(
    data: schemas.OperatorCreate,
    db: Session = Depends(get_db),
):
    operator = operators_service.create_operator(db, data)
    return operator


@router.get(
    "/",
    response_model=List[schemas.OperatorRead],
)
def list_operators(
    db: Session = Depends(get_db),
):
    operators = operators_service.list_operators(db)
    return operators


@router.get(
    "/{operator_id}",
    response_model=schemas.OperatorRead,
)
def get_operator(
    operator_id: int,
    db: Session = Depends(get_db),
):
    operator = operators_service.get_operator(db, operator_id)
    if operator is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Operator not found",
        )
    return operator


@router.patch(
    "/{operator_id}",
    response_model=schemas.OperatorRead,
)
def update_operator(
    operator_id: int,
    data: schemas.OperatorUpdate,
    db: Session = Depends(get_db),
):

    operator = operators_service.update_operator(db, operator_id, data)
    if operator is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Operator not found",
        )
    return operator
