from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Optional
import enum
from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Enum as SAEnum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Base(DeclarativeBase):
    pass


class UserRole(str, enum.Enum):
    USER = "USER"
    ADMIN = "ADMIN"


class OrderStatus(str, enum.Enum):
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)

    role: Mapped[UserRole] = mapped_column(
        SAEnum(UserRole, native_enum=False, length=20),
        default=UserRole.USER,
        nullable=False,
    )

    total_orders: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)

    orders: Mapped[list["Order"]] = relationship(back_populates="user")


class Donut(Base):
    __tablename__ = "donuts"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    desc: Mapped[str] = mapped_column(Text, default="", nullable=False)

    # Local static path (/static/uploads/<file>) or external http(s) URL.
    photo: Mapped[Optional[str]] = mapped_column(String(2048), nullable=True)

    # Example:
    # {
    #   "weight_kg": 0.06,
    #   "glaze": "chocolate",
    #   "box_size": 12
    # }
    specs: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        default=utcnow,
        onupdate=utcnow,
        nullable=True,
    )

    orders: Mapped[list["Order"]] = relationship(back_populates="donut")
    batches: Mapped[list["DonutBatch"]] = relationship(
        back_populates="donut",
        cascade="all, delete-orphan",
    )

class News(Base):
    __tablename__ = "news"

    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    photo: Mapped[Optional[str]] = mapped_column(String(2048), nullable=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)

    action_donut_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("donuts.id"),
        nullable=True,
    )
    action_donut: Mapped[Optional["Donut"]] = relationship("Donut")

    @property
    def actions(self) -> Optional[str]:
        if self.action_donut_id is None:
            return None
        return f"/donut/{self.action_donut_id}"


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    donut_id: Mapped[int] = mapped_column(ForeignKey("donuts.id"), nullable=False, index=True)

    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    total_kg: Mapped[Decimal] = mapped_column(Numeric(10, 3), nullable=False)
    cost: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

    status: Mapped[OrderStatus] = mapped_column(
        SAEnum(OrderStatus, native_enum=False, length=20),
        default=OrderStatus.PENDING,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)
    estimated_completion: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    user: Mapped["User"] = relationship(back_populates="orders")
    donut: Mapped["Donut"] = relationship(back_populates="orders")

    @property
    def product(self) -> "Donut":
        return self.donut


class DonutBatch(Base):
    __tablename__ = "donut_batches"

    id: Mapped[int] = mapped_column(primary_key=True)

    donut_id: Mapped[int] = mapped_column(ForeignKey("donuts.id"), nullable=False, index=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    quantity_kg: Mapped[Decimal] = mapped_column(Numeric(10, 3), nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)

    donut: Mapped["Donut"] = relationship(back_populates="batches")