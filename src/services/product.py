from fastapi import HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

import src.repositories.category as categories_repo
import src.repositories.product as products_repo
from src.models.product import Product
from src.schemas.product import ProductCreate, ProductUpdate


def list_products(db: Session) -> list[Product]:
    """Lista los productos."""
    return products_repo.get_all(db)


def create_product(db: Session, payload: ProductCreate) -> Product:
    """Crea un producto asociado a una categoría existente."""
    category = categories_repo.get_by_id(db, payload.category_id)
    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='La categoría no existe',
        )

    try:
        product = products_repo.create(db, payload.model_dump())
        db.commit()
        db.refresh(product)
        return product
    except SQLAlchemyError:
        db.rollback()
        raise


def update_product(
    db: Session,
    product_id: int,
    payload: ProductUpdate,
) -> Product:
    """Actualiza un producto existente."""
    product = products_repo.get_by_id(db, product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='El producto no existe',
        )

    changes = payload.model_dump(exclude_unset=True)

    if 'category_id' in changes:
        category = categories_repo.get_by_id(db, changes['category_id'])
        if category is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='La categoría no existe',
            )

    try:
        product = products_repo.update(db, product, changes)
        db.commit()
        db.refresh(product)
        return product
    except SQLAlchemyError:
        db.rollback()
        raise


def delete_product(db: Session, product_id: int) -> dict[str, str]:
    """Elimina un producto existente."""
    product = products_repo.get_by_id(db, product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='El producto no existe',
        )

    try:
        products_repo.delete(db, product)
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise

    return {'message': 'Producto eliminado'}
