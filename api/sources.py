from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from db import get_db
import schemas
from services import sources as sources_service

router = APIRouter(
    prefix="/sources",
    tags=["sources"],
)


@router.post(
    "/",
    response_model=schemas.SourceRead,
    status_code=status.HTTP_201_CREATED,
)
def create_source(
    data: schemas.SourceCreate,
    db: Session = Depends(get_db),
):
    source = sources_service.create_source(db, data)
    return source


@router.get(
    "/",
    response_model=List[schemas.SourceRead],
)
def list_sources(
    db: Session = Depends(get_db),
):
    sources = sources_service.list_sources(db)
    return sources


@router.get(
    "/{source_id}",
    response_model=schemas.SourceWithWeightsRead,
)
def get_source(
    source_id: int,
    db: Session = Depends(get_db),
):
    source = sources_service.get_source(db, source_id)
    if source is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Source not found",
        )
    return source


@router.patch(
    "/{source_id}",
    response_model=schemas.SourceRead,
)
def update_source(
    source_id: int,
    data: schemas.SourceUpdate,
    db: Session = Depends(get_db),
):
    source = sources_service.update_source(db, source_id, data)
    if source is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Source not found",
        )
    return source


@router.post(
    "/{source_id}/weights",
    response_model=schemas.SourceWithWeightsRead,
)
def set_source_weights(
    source_id: int,
    data: schemas.WeightsUpdate,
    db: Session = Depends(get_db),
):
    source = sources_service.set_source_weights(db, source_id, data)
    if source is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Source not found",
        )
    return source
