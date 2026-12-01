from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.category import Category


def get_all(db: Session) -> list[Category]:
    """Obtiene todas las categorías."""
    return list(db.scalars(select(Category).order_by(Category.id)))


def get_by_id(db: Session, category_id: int) -> Optional[Category]:
    """Obtiene una categoría por su ID."""
    return db.get(Category, category_id)


def get_by_name(db: Session, name: str) -> Optional[Category]:
    """Obtiene una categoría por su nombre."""
    return db.scalar(select(Category).where(Category.name == name))


def create(db: Session, data: dict) -> Category:
    """Agrega una categoría a la sesión."""
    category = Category(**data)
    db.add(category)
    db.flush()
    return category


def update(db: Session, category: Category, changes: dict) -> Category:
    """Aplica cambios a una categoría."""
    for key, value in changes.items():
        setattr(category, key, value)
    db.flush()
    return category


def delete(db: Session, category: Category) -> None:
    """Marca una categoría para eliminar."""
    db.delete(category)
    db.flush()
