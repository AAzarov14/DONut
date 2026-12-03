from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.models import OrderStatus, UserRole
from app.utils import ensure_utc_naive, normalize_photo_url


class PhotoValidationMixin(BaseModel):
    @field_validator("photo", check_fields=False)
    @classmethod
    def validate_photo(cls, value: str | None) -> str | None:
        return normalize_photo_url(value)


class SpecsValidationMixin(BaseModel):
    @field_validator("specs", check_fields=False)
    @classmethod
    def validate_specs(cls, value: dict[str, Any] | None) -> dict[str, Any]:
        if value is None:
            raise ValueError("Specs must be an object")

        for key in ("weight_kg", "weight"):
            if key in value:
                try:
                    weight = Decimal(str(value[key]))
                except Exception:
                    raise ValueError("Spec weight_kg must be a number")

                if weight <= 0:
                    raise ValueError("Spec weight_kg must be greater than 0")

        return value


class UserCreate(BaseModel):
    email: EmailStr
    name: str = Field(min_length=1, max_length=255)
    password: str = Field(min_length=8, max_length=72)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.lower()

    @field_validator("password")
    @classmethod
    def validate_password_bytes(cls, value: str) -> str:
        if len(value.encode("utf-8")) > 72:
            raise ValueError("Password must not exceed 72 bytes")
        return value


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    name: str
    role: UserRole
    total_orders: int


class LoginRequest(BaseModel):
    email: EmailStr
    password: str

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.lower()


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class DonutCreate(PhotoValidationMixin, SpecsValidationMixin):
    name: str = Field(min_length=1, max_length=255)
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    desc: str = ""
    photo: str | None = None
    specs: dict[str, Any] = Field(default_factory=dict)
    is_active: bool = True


class DonutUpdate(PhotoValidationMixin, SpecsValidationMixin):
    """
    PATCH payload. Only provided fields are updated.
    Sending photo=null or photo="" removes the photo.
    Specs are replaced, not merged.
    """

    name: str | None = Field(default=None, min_length=1, max_length=255)
    price: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    desc: str | None = None
    photo: str | None = None
    specs: dict[str, Any] | None = None
    is_active: bool | None = None


class DonutOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    price: Decimal
    desc: str
    photo: str | None
    specs: dict[str, Any]
    is_active: bool


class AdminDonutOut(DonutOut):
    created_at: datetime
    updated_at: datetime | None


class UploadOut(BaseModel):
    url: str


class BatchCreate(BaseModel):
    expires_at: datetime
    quantity_kg: Decimal = Field(gt=0, max_digits=10, decimal_places=3)

    @field_validator("expires_at")
    @classmethod
    def normalize_expires_at(cls, value: datetime) -> datetime:
        return ensure_utc_naive(value)


class BatchOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    donut_id: int
    expires_at: datetime
    quantity_kg: Decimal


class NewsCreate(PhotoValidationMixin):
    title: str = Field(min_length=1, max_length=255)
    photo: str | None = Field(default=None, max_length=2048)
    content: str = Field(min_length=1)
    action_donut_id: int | None = None


class NewsOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    title: str
    photo: str | None
    content: str
    actions: str | None


class OrderCreate(BaseModel):
    donut_id: int = Field(ge=1)
    quantity: int = Field(gt=0, le=1_000_000)


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    product: DonutOut
    cost: Decimal
    status: OrderStatus
    estimated_completion: datetime

class NewsUpdate(PhotoValidationMixin):
    """
    PATCH payload for news. Only provided fields are updated.
    Sending photo=null or photo="" removes the photo.
    """

    title: str | None = Field(default=None, min_length=1, max_length=255)
    photo: str | None = Field(default=None, max_length=2048)
    content: str | None = Field(default=None, min_length=1)
    action_donut_id: int | None = None