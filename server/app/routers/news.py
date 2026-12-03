from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Donut, News
from app.schemas import NewsCreate, NewsOut, NewsUpdate
from app.security import get_current_admin
from app.services.storage import delete_local_photo

router = APIRouter(prefix="/news", tags=["news"])


def get_news_or_404(db: Session, news_id: int) -> News:
    news = db.get(News, news_id)
    if news is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="News not found",
        )
    return news


@router.get("", response_model=list[NewsOut])
def list_news(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    stmt = (
        select(News)
        .order_by(News.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return db.scalars(stmt).all()


@router.get("/{news_id}", response_model=NewsOut)
def get_news(news_id: int, db: Session = Depends(get_db)):
    return get_news_or_404(db, news_id)


@router.post(
    "",
    response_model=NewsOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(get_current_admin)],
)
def create_news(payload: NewsCreate, db: Session = Depends(get_db)):
    if payload.action_donut_id is not None:
        donut = db.get(Donut, payload.action_donut_id)
        if donut is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Donut not found",
            )

    news = News(**payload.model_dump())

    db.add(news)
    db.commit()
    db.refresh(news)

    return news


@router.patch(
    "/{news_id}",
    response_model=NewsOut,
    dependencies=[Depends(get_current_admin)],
)
def update_news(
    news_id: int,
    payload: NewsUpdate,
    db: Session = Depends(get_db),
):
    news = get_news_or_404(db, news_id)

    data = payload.model_dump(exclude_unset=True)
    if not data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update",
        )

    if "action_donut_id" in data and data["action_donut_id"] is not None:
        donut = db.get(Donut, data["action_donut_id"])
        if donut is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Donut not found",
            )

    old_photo = news.photo

    for field, value in data.items():
        setattr(news, field, value)

    db.commit()
    db.refresh(news)

    if news.photo != old_photo:
        delete_local_photo(old_photo)

    return news


@router.delete(
    "/{news_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(get_current_admin)],
)
def delete_news(news_id: int, db: Session = Depends(get_db)):
    news = get_news_or_404(db, news_id)

    photo = news.photo

    db.delete(news)
    db.commit()

    delete_local_photo(photo)

    return Response(status_code=status.HTTP_204_NO_CONTENT)