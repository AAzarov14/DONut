"""Seed database with basic demo data (without photos)."""

from __future__ import annotations

import argparse
from datetime import timedelta
from decimal import Decimal

from sqlalchemy import func, select

from app.config import get_settings
from app.database import SessionLocal, engine
from app.migrations import ensure_donut_columns
from app.models import (
    Base,
    Donut,
    DonutBatch,
    News,
    Order,
    OrderStatus,
    User,
    UserRole,
    utcnow,
)
from app.security import hash_password
from app.services.ordering import calculate_estimated_completion

settings = get_settings()

PRICE_QUANT = Decimal("0.01")
KG_QUANT = Decimal("0.001")

DEFAULT_ADMIN_EMAIL = "admin@example.com"
DEFAULT_ADMIN_PASSWORD = "Admin123!"

DEFAULT_USER_EMAIL = "user@example.com"
DEFAULT_USER_PASSWORD = "User123!"

DONUT_CLASSIC = "Классический глазурованный"
DONUT_CHOCOLATE = "Шоколадный бокс"
DONUT_VEGAN = "Веганский ягодный"

DONUTS = [
    {
        "old_name": "Classic Glazed",
        "name": DONUT_CLASSIC,
        "price": Decimal("900.00"),
        "desc": "Классический глазурованный пончик для оптовых заказов.",
        "specs": {
            "weight_kg": 0.05,
            "вкус": "ваниль",
        },
    },
    {
        "old_name": "Chocolate Box",
        "name": DONUT_CHOCOLATE,
        "price": Decimal("1200.00"),
        "desc": "Пончик с шоколадной глазурью. Хорошо подходит для коробочных заказов.",
        "specs": {
            "weight_kg": 0.06,
            "глазурь": "шоколадная",
            "размер коробки": 12,
        },
    },
    {
        "old_name": "Vegan Berry",
        "name": DONUT_VEGAN,
        "price": Decimal("1500.00"),
        "desc": "Веганский пончик с ягодной начинкой.",
        "specs": {
            "weight_kg": 0.055,
            "веганский": True,
            "начинка": "ягодная",
        },
    },
]

NEWS_ITEMS = [
    {
        "old_title": "Welcome to Donut B2B",
        "title": "Добро пожаловать в оптовый сервис пончиков",
        "content": "Мы продаём свежие пончики для бизнеса. Доступны оптовые заказы.",
        "action": None,
    },
    {
        "old_title": "Chocolate Box Discount",
        "title": "Скидка на шоколадные боксы",
        "content": "На этой неделе действуют особые условия на заказ шоколадных боксов.",
        "action": DONUT_CHOCOLATE,
    },
    {
        "old_title": "New Vegan Donut",
        "title": "Новый веганский пончик",
        "content": "Новый веганский ягодный пончик доступен для бизнес-заказов.",
        "action": DONUT_VEGAN,
    },
]

ORDER_PLAN = [
    (DONUT_CLASSIC, 20),
    (DONUT_CHOCOLATE, 10),
]


def yes_no(value: bool) -> str:
    return "да" if value else "нет"


def get_or_create_user(
    db,
    email: str,
    name: str,
    password: str,
    role: UserRole,
    update_existing: bool = False,
) -> tuple[User, bool, bool]:
    """
    Returns:
        user, created, role_updated
    """
    email = email.lower()

    user = db.scalar(select(User).where(User.email == email))

    role_updated = False

    if user:
        if role == UserRole.ADMIN and user.role != UserRole.ADMIN:
            user.role = UserRole.ADMIN
            role_updated = True

        if update_existing and user.name != name:
            user.name = name

        return user, False, role_updated

    user = User(
        email=email,
        name=name,
        hashed_password=hash_password(password),
        role=role,
    )

    db.add(user)
    db.flush()

    return user, True, False


def get_or_create_donut(
    db,
    item: dict,
    update_existing: bool = False,
) -> tuple[Donut, bool]:
    name = item["name"]

    donut = db.scalar(
        select(Donut).where(func.lower(Donut.name) == name.lower())
    )

    if donut:
        if update_existing:
            donut.desc = item["desc"]
            donut.specs = item["specs"]

        return donut, False

    old_name = item.get("old_name")

    if update_existing and old_name:
        donut = db.scalar(
            select(Donut).where(func.lower(Donut.name) == old_name.lower())
        )

        if donut:
            donut.name = name
            donut.desc = item["desc"]
            donut.specs = item["specs"]

            return donut, False

    donut = Donut(
        name=name,
        price=item["price"].quantize(PRICE_QUANT),
        desc=item["desc"],
        photo=None,
        specs=item["specs"],
        is_active=True,
    )

    db.add(donut)
    db.flush()

    return donut, True


def ensure_batches(db, donut: Donut) -> int:
    """
    Create demo FEFO batches only if this donut has no batches yet.
    """
    batches_count = db.scalar(
        select(func.count(DonutBatch.id)).where(
            DonutBatch.donut_id == donut.id
        )
    )

    if batches_count:
        return 0

    now = utcnow()

    db.add_all(
        [
            DonutBatch(
                donut_id=donut.id,
                expires_at=now + timedelta(days=2),
                quantity_kg=Decimal("12.500").quantize(KG_QUANT),
            ),
            DonutBatch(
                donut_id=donut.id,
                expires_at=now + timedelta(days=5),
                quantity_kg=Decimal("25.000").quantize(KG_QUANT),
            ),
        ]
    )

    db.flush()

    return 2


def get_or_create_news(
    db,
    title: str,
    content: str,
    action_donut_id: int | None,
    old_title: str | None = None,
    update_existing: bool = False,
) -> tuple[News, bool]:
    news = db.scalar(select(News).where(News.title == title))

    if news:
        if update_existing:
            news.content = content
            news.action_donut_id = action_donut_id

        return news, False

    if update_existing and old_title:
        news = db.scalar(select(News).where(News.title == old_title))

        if news:
            news.title = title
            news.content = content
            news.action_donut_id = action_donut_id

            return news, False

    news = News(
        title=title,
        photo=None,
        content=content,
        action_donut_id=action_donut_id,
    )

    db.add(news)
    db.flush()

    return news, True


def seed_orders(db, user: User, donuts_by_name: dict[str, Donut]) -> int:
    """
    Create demo orders only if there are no orders in the database.
    """
    existing_order = db.scalar(select(Order.id).limit(1))

    if existing_order:
        return 0

    created = 0

    for donut_name, quantity in ORDER_PLAN:
        donut = donuts_by_name.get(donut_name)

        if donut is None:
            continue

        total_kg, estimated_completion = calculate_estimated_completion(
            session=db,
            donut=donut,
            quantity=quantity,
        )

        cost = (donut.price * Decimal(quantity)).quantize(PRICE_QUANT)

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

        db.add(order)
        created += 1

    return created


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Заполнить базу данных базовыми демо-значениями без фото."
    )

    parser.add_argument(
        "--with-orders",
        action="store_true",
        help="Создать демо-заказы для обычного пользователя.",
    )

    parser.add_argument(
        "--force",
        action="store_true",
        help="Разрешить заполнение в окружении PRODUCTION.",
    )

    parser.add_argument(
        "--update-existing",
        action="store_true",
        help="Обновить существующие демо-записи русскими значениями.",
    )

    args = parser.parse_args()

    if settings.environment.upper() == "PRODUCTION" and not args.force:
        print(
            "Заполнение отключено в PRODUCTION. "
            "Используйте --force, если действительно хотите заполнить БД демо-данными."
        )
        return 1

    Base.metadata.create_all(bind=engine)
    ensure_donut_columns()

    db = SessionLocal()

    try:
        admin_email = (settings.admin_email or DEFAULT_ADMIN_EMAIL).lower()
        admin_password = settings.admin_password or DEFAULT_ADMIN_PASSWORD

        admin_name = settings.admin_name or ""
        if admin_name.strip() == "" or admin_name.strip() == "Admin":
            admin_name = "Админ"

        admin, admin_created, admin_role_updated = get_or_create_user(
            db=db,
            email=admin_email,
            name=admin_name,
            password=admin_password,
            role=UserRole.ADMIN,
            update_existing=args.update_existing,
        )

        user, user_created, _ = get_or_create_user(
            db=db,
            email=DEFAULT_USER_EMAIL,
            name="Демо Пользователь",
            password=DEFAULT_USER_PASSWORD,
            role=UserRole.USER,
            update_existing=args.update_existing,
        )

        donuts_by_name: dict[str, Donut] = {}
        donuts_created = 0
        batches_created = 0

        for item in DONUTS:
            donut, created = get_or_create_donut(
                db=db,
                item=item,
                update_existing=args.update_existing,
            )

            donuts_by_name[donut.name] = donut

            if created:
                donuts_created += 1

            batches_created += ensure_batches(db, donut)

        news_created = 0

        for item in NEWS_ITEMS:
            action_donut_id = None

            if item["action"]:
                action_donut = donuts_by_name.get(item["action"])

                if action_donut is None:
                    continue

                action_donut_id = action_donut.id

            _, created = get_or_create_news(
                db=db,
                title=item["title"],
                content=item["content"],
                action_donut_id=action_donut_id,
                old_title=item.get("old_title"),
                update_existing=args.update_existing,
            )

            if created:
                news_created += 1

        orders_created = 0

        if args.with_orders:
            orders_created = seed_orders(
                db=db,
                user=user,
                donuts_by_name=donuts_by_name,
            )

        db.commit()

        print("Заполнение БД завершено")

        print(
            f"Админ: {admin_email} "
            f"создан={yes_no(admin_created)} "
            f"роль_обновлена={yes_no(admin_role_updated)}"
        )

        if not settings.admin_email or not settings.admin_password:
            print(
                "Использованы данные администратора по умолчанию: "
                f"{DEFAULT_ADMIN_EMAIL} / {DEFAULT_ADMIN_PASSWORD}"
            )
            print("Сразу измените эти учётные данные.")

        print(
            f"Пользователь: {DEFAULT_USER_EMAIL} "
            f"создан={yes_no(user_created)}"
        )

        if user_created:
            print(
                "Пароль пользователя по умолчанию: "
                f"{DEFAULT_USER_PASSWORD}"
            )

        print(f"Пончиков создано: {donuts_created}")
        print(f"Партий создано: {batches_created}")
        print(f"Новостей создано: {news_created}")
        print(f"Заказов создано: {orders_created}")

        if args.update_existing:
            print("Существующие демо-записи обновлены русскими значениями.")

        return 0

    except Exception as exc:
        db.rollback()
        print(f"Seed failed: {exc}")
        return 1

    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())