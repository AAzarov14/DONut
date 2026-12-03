import logging

from sqlalchemy import inspect, text

from app.database import engine

logger = logging.getLogger("app.migrations")


def ensure_donut_columns() -> None:
    """
    Minimal in-place schema update for the new Donut fields.
    Use Alembic for real migrations in production.
    """
    inspector = inspect(engine)

    if "donuts" not in inspector.get_table_names():
        return

    columns = {column["name"] for column in inspector.get_columns("donuts")}
    dialect = engine.dialect.name

    statements: list[str] = []

    if "photo" not in columns:
        statements.append("ALTER TABLE donuts ADD COLUMN photo VARCHAR(2048)")

    if "is_active" not in columns:
        default_value = "1" if dialect == "sqlite" else "TRUE"
        statements.append(
            f"ALTER TABLE donuts ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT {default_value}"
        )

    if "updated_at" not in columns:
        column_type = "DATETIME" if dialect == "sqlite" else "TIMESTAMP"
        statements.append(f"ALTER TABLE donuts ADD COLUMN updated_at {column_type}")

    if not statements:
        return

    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))

    logger.warning("Lightweight schema update applied. Use Alembic for real migrations.")