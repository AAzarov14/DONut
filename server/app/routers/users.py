from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Order, User, UserRole
from app.schemas import OrderOut
from app.security import get_current_user

router = APIRouter(prefix="/users", tags=["users"])


def get_user_orders(
    db: Session,
    user_id: int,
    skip: int,
    limit: int,
):
    stmt = (
        select(Order)
        .options(joinedload(Order.donut))
        .where(Order.user_id == user_id)
        .order_by(Order.created_at.desc())
        .offset(skip)
        .limit(limit)
    )

    return db.scalars(stmt).unique().all()


@router.get("/me/orders", response_model=list[OrderOut])
def my_orders(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_user_orders(
        db=db,
        user_id=current_user.id,
        skip=skip,
        limit=limit,
    )


@router.get("/{user_id}/orders", response_model=list[OrderOut])
def user_orders(
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.id != user_id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions",
        )

    target_user = db.get(User, user_id)
    if target_user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    return get_user_orders(
        db=db,
        user_id=user_id,
        skip=skip,
        limit=limit,
    )