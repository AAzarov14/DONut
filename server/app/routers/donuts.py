from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Donut
from app.schemas import DonutOut

router = APIRouter(prefix="/donuts", tags=["donuts"])


@router.get("", response_model=list[DonutOut])
def list_donuts(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=200),
    q: str | None = Query(default=None, max_length=255),
    db: Session = Depends(get_db),
):
    stmt = select(Donut).where(Donut.is_active.is_(True))

    if q:
        stmt = stmt.where(Donut.name.ilike(f"%{q}%"))

    stmt = stmt.order_by(Donut.id.desc()).offset(skip).limit(limit)

    return db.scalars(stmt).all()


@router.get("/{donut_id}", response_model=DonutOut)
def get_donut(donut_id: int, db: Session = Depends(get_db)):
    donut = db.get(Donut, donut_id)

    if donut is None or not donut.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Donut not found",
        )

    return donut