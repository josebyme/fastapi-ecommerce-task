from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

import src.repositories.order as orders_repo
import src.repositories.order_item as order_items_repo
import src.repositories.product as products_repo
from src.models.order import Order
from src.models.user import User
from src.schemas.order import OrderCreate


def create_order(
    db: Session,
    payload: OrderCreate,
    current_user: User,
) -> Order:
    product_ids = [item.product_id for item in payload.items]

    if len(product_ids) != len(set(product_ids)):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='No se puede repetir un producto en la orden',
        )

    try:
        products = products_repo.get_by_ids_for_update(db, product_ids)
        products_by_id = {product.id: product for product in products}

        missing_ids = set(product_ids) - set(products_by_id)
        if missing_ids:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Uno o más productos no existen',
            )

        total_amount = Decimal('0.00')
        items_data: list[dict] = []

        for requested_item in payload.items:
            product = products_by_id[requested_item.product_id]

            if not product.is_active:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail='Uno o más productos están inactivos',
                )

            if product.stock < requested_item.quantity:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail='No hay suficiente stock para uno o más productos',
                )

            total_amount += product.price * requested_item.quantity
            items_data.append(
                {
                    'product_id': product.id,
                    'quantity': requested_item.quantity,
                    'unit_price': product.price,
                }
            )

        order = orders_repo.create(
            db,
            user_id=current_user.id,
            total_amount=total_amount,
        )

        for item_data in items_data:
            item_data['order_id'] = order.id

        order_items_repo.create_many(db, items_data)

        for requested_item in payload.items:
            product = products_by_id[requested_item.product_id]
            products_repo.update(
                db,
                product,
                {'stock': product.stock - requested_item.quantity},
            )

        db.commit()
        db.refresh(order)
        return order

    except HTTPException:
        db.rollback()
        raise
    except SQLAlchemyError:
        db.rollback()
        raise


def list_orders(db: Session, current_user: User) -> list[Order]:
    if current_user.role == 'admin':
        return orders_repo.get_all(db)

    return orders_repo.get_by_user_id(db, current_user.id)


def get_order(
    db: Session,
    order_id: int,
    current_user: User,
) -> Order:
    order = orders_repo.get_by_id(db, order_id)
    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='La orden no existe',
        )

    if order.user_id != current_user.id and current_user.role != 'admin':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='No tienes permiso para consultar esta orden',
        )

    return order
