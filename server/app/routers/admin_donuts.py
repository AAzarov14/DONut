from decimal import Decimal

from fastapi import APIRouter, Depends, File, HTTPException, Query, Response, UploadFile, status
from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Donut, DonutBatch, News, Order
from app.schemas import AdminDonutOut, BatchCreate, BatchOut, DonutCreate, DonutUpdate
from app.security import get_current_admin
from app.services.storage import delete_local_photo, save_upload_image

router = APIRouter(
    prefix="/admin/donuts",
    tags=["admin: donuts"],
    dependencies=[Depends(get_current_admin)],
)

PRICE_QUANT = Decimal("0.01")
KG_QUANT = Decimal("0.001")


def get_donut_or_404(db: Session, donut_id: int) -> Donut:
    donut = db.get(Donut, donut_id)
    if donut is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Donut not found",
        )
    return donut


def ensure_name_is_free(db: Session, name: str, exclude_id: int | None = None) -> None:
    stmt = select(Donut.id).where(func.lower(Donut.name) == name.lower())
    if exclude_id is not None:
        stmt = stmt.where(Donut.id != exclude_id)

    if db.scalar(stmt):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Donut already exists",
        )


@router.get("", response_model=list[AdminDonutOut])
def list_donuts(
    include_inactive: bool = True,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=200),
    db: Session = Depends(get_db),
):
    stmt = select(Donut)

    if not include_inactive:
        stmt = stmt.where(Donut.is_active.is_(True))

    stmt = stmt.order_by(Donut.id.desc()).offset(skip).limit(limit)

    return db.scalars(stmt).all()


@router.get("/{donut_id}", response_model=AdminDonutOut)
def get_donut(donut_id: int, db: Session = Depends(get_db)):
    return get_donut_or_404(db, donut_id)


@router.post(
    "",
    response_model=AdminDonutOut,
    status_code=status.HTTP_201_CREATED,
)
def create_donut(payload: DonutCreate, db: Session = Depends(get_db)):
    ensure_name_is_free(db, payload.name)

    data = payload.model_dump()
    data["price"] = data["price"].quantize(PRICE_QUANT)

    donut = Donut(**data)

    db.add(donut)
    db.commit()
    db.refresh(donut)

    return donut


@router.patch("/{donut_id}", response_model=AdminDonutOut)
def update_donut(
    donut_id: int,
    payload: DonutUpdate,
    db: Session = Depends(get_db),
):
    donut = get_donut_or_404(db, donut_id)

    data = payload.model_dump(exclude_unset=True)
    if not data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update",
        )

    if "name" in data:
        ensure_name_is_free(db, data["name"], exclude_id=donut.id)

    if "price" in data:
        data["price"] = data["price"].quantize(PRICE_QUANT)

    old_photo = donut.photo

    for field, value in data.items():
        setattr(donut, field, value)

    db.commit()
    db.refresh(donut)

    if donut.photo != old_photo:
        delete_local_photo(old_photo)

    return donut


@router.delete("/{donut_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_donut(donut_id: int, db: Session = Depends(get_db)):
    donut = get_donut_or_404(db, donut_id)

    has_orders = db.scalar(
        select(Order.id).where(Order.donut_id == donut.id).limit(1)
    )
    if has_orders:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Donut has orders and cannot be deleted. Set is_active to false instead",
        )

    photo = donut.photo

    # News must not keep a dangling action link.
    db.execute(
        update(News)
        .where(News.action_donut_id == donut.id)
        .values(action_donut_id=None)
    )

    db.delete(donut)  # batches are removed by ORM cascade
    db.commit()

    delete_local_photo(photo)

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{donut_id}/photo", response_model=AdminDonutOut)
def upload_donut_photo(
    donut_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    donut = get_donut_or_404(db, donut_id)

    new_photo = save_upload_image(file)
    old_photo = donut.photo

    donut.photo = new_photo

    try:
        db.commit()
    except Exception:
        db.rollback()
        delete_local_photo(new_photo)
        raise

    db.refresh(donut)
    delete_local_photo(old_photo)

    return donut


@router.delete("/{donut_id}/photo", response_model=AdminDonutOut)
def delete_donut_photo(donut_id: int, db: Session = Depends(get_db)):
    donut = get_donut_or_404(db, donut_id)

    old_photo = donut.photo
    if old_photo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Donut has no photo",
        )

    donut.photo = None
    db.commit()
    db.refresh(donut)

    delete_local_photo(old_photo)

    return donut


@router.get("/{donut_id}/batches", response_model=list[BatchOut])
def list_donut_batches(donut_id: int, db: Session = Depends(get_db)):
    get_donut_or_404(db, donut_id)

    stmt = (
        select(DonutBatch)
        .where(DonutBatch.donut_id == donut_id)
        .order_by(DonutBatch.expires_at.asc())
    )

    return db.scalars(stmt).all()


@router.post(
    "/{donut_id}/batches",
    response_model=BatchOut,
    status_code=status.HTTP_201_CREATED,
)
def create_donut_batch(
    donut_id: int,
    payload: BatchCreate,
    db: Session = Depends(get_db),
):
    get_donut_or_404(db, donut_id)

    batch = DonutBatch(
        donut_id=donut_id,
        expires_at=payload.expires_at,
        quantity_kg=payload.quantity_kg.quantize(KG_QUANT),
    )

    db.add(batch)
    db.commit()
    db.refresh(batch)

    return batch


@router.delete(
    "/{donut_id}/batches/{batch_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_donut_batch(
    donut_id: int,
    batch_id: int,
    db: Session = Depends(get_db),
):
    get_donut_or_404(db, donut_id)

    batch = db.get(DonutBatch, batch_id)
    if batch is None or batch.donut_id != donut_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Batch not found",
        )

    db.delete(batch)
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)