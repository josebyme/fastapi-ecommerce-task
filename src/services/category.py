from fastapi import HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

import src.repositories.category as categories_repo
from src.models.category import Category
from src.schemas.category import CategoryCreate, CategoryUpdate


def list_categories(db: Session) -> list[Category]:
    """Lista las categorías."""
    return categories_repo.get_all(db)


def get_category(db: Session, category_id: int) -> Category:
    """Obtiene una categoría o responde con 404."""
    category = categories_repo.get_by_id(db, category_id)
    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='La categoría no existe',
        )
    return category


def create_category(db: Session, payload: CategoryCreate) -> Category:
    """Crea una categoría si su nombre no está registrado."""
    existing = categories_repo.get_by_name(db, payload.name)
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='El nombre de la categoría ya existe',
        )

    try:
        category = categories_repo.create(db, payload.model_dump())
        db.commit()
        db.refresh(category)
        return category
    except SQLAlchemyError:
        db.rollback()
        raise


def update_category(
    db: Session,
    category_id: int,
    payload: CategoryUpdate,
) -> Category:
    """Actualiza una categoría existente."""
    category = get_category(db, category_id)
    changes = payload.model_dump(exclude_unset=True)

    if 'name' in changes:
        if changes['name'] is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='El nombre no puede estar vacío',
            )

        existing = categories_repo.get_by_name(db, changes['name'])
        if existing is not None and existing.id != category_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail='Ya existe una categoría con ese nombre',
            )

    try:
        category = categories_repo.update(db, category, changes)
        db.commit()
        db.refresh(category)
        return category
    except SQLAlchemyError:
        db.rollback()
        raise


def delete_category(db: Session, category_id: int) -> dict[str, str]:
    """Elimina una categoría existente."""
    category = get_category(db, category_id)

    try:
        categories_repo.delete(db, category)
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise

    return {'message': 'Categoría eliminada'}
