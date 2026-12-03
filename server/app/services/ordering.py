from __future__ import annotations

from datetime import timedelta
from decimal import Decimal, ROUND_CEILING

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.config import get_settings
from app.models import Donut, DonutBatch, Order, OrderStatus, User, utcnow
from app.utils import ensure_utc_naive

settings = get_settings()

KG_QUANT = Decimal("0.001")
PRICE_QUANT = Decimal("0.01")

_FALLBACK_WEIGHT_KG = Decimal("0.05")
_FALLBACK_CAPACITY_KG = Decimal("720")

DEFAULT_DONUT_WEIGHT_KG = (
    Decimal(str(settings.default_donut_weight_kg))
    if settings.default_donut_weight_kg > 0
    else _FALLBACK_WEIGHT_KG
)

DAILY_PRODUCTION_CAPACITY_KG = (
    Decimal(str(settings.daily_production_capacity_kg))
    if settings.daily_production_capacity_kg > 0
    else _FALLBACK_CAPACITY_KG
)


def get_donut_weight(donut: Donut) -> Decimal:
    """
    Weight per one donut in kg.

    Expected donut spec:
    {
        "weight_kg": 0.06
    }

    If missing or invalid, default weight is used.
    """
    specs = donut.specs or {}

    raw_weight = specs.get("weight_kg", specs.get("weight"))
    if raw_weight is None:
        return DEFAULT_DONUT_WEIGHT_KG

    try:
        weight = Decimal(str(raw_weight))
    except Exception:
        return DEFAULT_DONUT_WEIGHT_KG

    if weight <= 0:
        return DEFAULT_DONUT_WEIGHT_KG

    return weight


def calculate_estimated_completion(
    session: Session,
    donut: Donut,
    quantity: int,
) -> tuple[Decimal, object]:
    """
    FEFO allocation:
    1. Take from existing donut batches ordered by closest expires_at.
    2. Skip expired batches.
    3. If stock is not enough, calculate production time using
       720 kg per day capacity.
    """
    required_kg = (get_donut_weight(donut) * Decimal(quantity)).quantize(KG_QUANT)

    now = utcnow()
    remaining = required_kg

    batches = session.scalars(
        select(DonutBatch)
        .where(
            DonutBatch.donut_id == donut.id,
            DonutBatch.quantity_kg > 0,
        )
        .order_by(DonutBatch.expires_at.asc())
    ).all()

    for batch in batches:
        if remaining <= 0:
            break

        expires_at = ensure_utc_naive(batch.expires_at)
        if expires_at <= now:
            continue

        available = Decimal(str(batch.quantity_kg))
        if available <= 0:
            continue

        take = available if available <= remaining else remaining

        batch.quantity_kg = (available - take).quantize(KG_QUANT)
        remaining = (remaining - take).quantize(KG_QUANT)

        session.flush()

    if remaining <= 0:
        return required_kg, now

    if DAILY_PRODUCTION_CAPACITY_KG <= 0:
        days = 1
    else:
        days = int(
            (remaining / DAILY_PRODUCTION_CAPACITY_KG).quantize(
                Decimal("1"),
                rounding=ROUND_CEILING,
            )
        )

    estimated_completion = now + timedelta(days=days)
    return required_kg, estimated_completion


def create_order(
    session: Session,
    user: User,
    donut: Donut,
    quantity: int,
) -> Order:
    total_kg, estimated_completion = calculate_estimated_completion(
        session=session,
        donut=donut,
        quantity=quantity,
    )

    cost = (donut.price * total_kg).quantize(PRICE_QUANT)

    order = Order(
        user_id=user.id,
        donut_id=donut.id,
        quantity=quantity,
        total_kg=total_kg,
        cost=cost,
        status=OrderStatus.PENDING,
        estimated_completion=estimated_completion,
    )

    user.total_orders += 1

    session.add(order)
    session.commit()

    stmt = (
        select(Order)
        .options(joinedload(Order.donut))
        .where(Order.id == order.id)
    )

    fresh_order = session.scalar(stmt)
    if fresh_order is None:
        raise RuntimeError("Order was not created")

    return fresh_order