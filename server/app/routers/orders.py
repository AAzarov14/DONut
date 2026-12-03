from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Donut, User
from app.schemas import OrderCreate, OrderOut
from app.security import get_current_user
from app.services.ordering import create_order

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post(
    "",
    response_model=OrderOut,
    status_code=status.HTTP_201_CREATED,
)
def create_order_endpoint(
    payload: OrderCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    donut = db.get(Donut, payload.donut_id)

    if donut is None or not donut.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Donut not found",
        )

    return create_order(
        session=db,
        user=current_user,
        donut=donut,
        quantity=payload.quantity,
    )