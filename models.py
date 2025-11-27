
from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from sqlalchemy import (
    String,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    Text,
)
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from db import Base


class Operator(Base):
    __tablename__ = "operators"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    load_limit: Mapped[int] = mapped_column(Integer, default=5)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, onupdate=datetime.now
    )

    # связи
    weights: Mapped[List[SourceOperatorWeight]] = relationship(
        back_populates="operator",
        cascade="all, delete-orphan",
    )
    contacts: Mapped[List[Contact]] = relationship(
        back_populates="operator",
    )

    def __repr__(self) -> str:
        return f"<Operator id={self.id} name={self.name!r}>"


class Lead(Base):
    __tablename__ = "leads"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    external_id: Mapped[str] = mapped_column(
        String,
        unique=True,
        index=True,
        nullable=False,
    )
    name: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now
    )

    contacts: Mapped[List[Contact]] = relationship(
        back_populates="lead",
    )

    def __repr__(self) -> str:
        return f"<Lead id={self.id} external_id={self.external_id!r}>"


class Source(Base):
    __tablename__ = "sources"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    # технический код источника
    code: Mapped[str] = mapped_column(
        String,
        unique=True,
        index=True,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now
    )

    weights: Mapped[List[SourceOperatorWeight]] = relationship(
        back_populates="source",
        cascade="all, delete-orphan",
    )
    contacts: Mapped[List[Contact]] = relationship(
        back_populates="source",
    )

    def __repr__(self) -> str:
        return f"<Source id={self.id} code={self.code!r}>"


class SourceOperatorWeight(Base):
    """
    Связка источник <=> оператор с числовым весом (долей трафика).

    Один источник может иметь много операторов,
    один оператор может обслуживать много источников.
    Это таблица "многие-ко-многим" с дополнительным полем weight.
    """

    __tablename__ = "source_operator_weights"

    id: Mapped[int] = mapped_column(primary_key=True)
    source_id: Mapped[int] = mapped_column(
        ForeignKey("sources.id"),
        index=True,
        nullable=False,
    )
    operator_id: Mapped[int] = mapped_column(
        ForeignKey("operators.id"),
        index=True,
        nullable=False,
    )
    weight: Mapped[int] = mapped_column(Integer, nullable=False)

    source: Mapped[Source] = relationship(
        back_populates="weights",
    )
    operator: Mapped[Operator] = relationship(
        back_populates="weights",
    )

    def __repr__(self) -> str:
        return (
            f"<SourceOperatorWeight source_id={self.source_id} "
            f"operator_id={self.operator_id} weight={self.weight}>"
        )


class Contact(Base):
    """
    Обращение лида из конкретного источника.

    Статус:
      - active   — обращение считается в нагрузку оператора
      - closed   — завершено, больше не в нагрузке
      - unassigned — не удалось назначить оператора (опционально)
    """

    __tablename__ = "contacts"

    id: Mapped[int] = mapped_column(primary_key=True)
    lead_id: Mapped[int] = mapped_column(
        ForeignKey("leads.id"),
        index=True,
        nullable=False,
    )
    source_id: Mapped[int] = mapped_column(
        ForeignKey("sources.id"),
        index=True,
        nullable=False,
    )
    operator_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("operators.id"),
        nullable=True,
        index=True,
    )

    status: Mapped[str] = mapped_column(
        String,
        default="active",
        nullable=False,
    )
    payload: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        nullable=False,
    )
    closed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        nullable=True,
    )

    lead: Mapped[Lead] = relationship(
        back_populates="contacts",
    )
    source: Mapped[Source] = relationship(
        back_populates="contacts",
    )
    operator: Mapped[Optional[Operator]] = relationship(
        back_populates="contacts",
    )

    def __repr__(self) -> str:
        return (
            f"<Contact id={self.id} lead_id={self.lead_id} "
            f"source_id={self.source_id} operator_id={self.operator_id}>"
        )
