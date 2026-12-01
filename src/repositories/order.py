from decimal import Decimal
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from src.models.order import Order


def create(
    db: Session,
    user_id: int,
    total_amount: Decimal,
) -> Order:
    order = Order(
        user_id=user_id,
        status='pending',
        total_amount=total_amount,
    )
    db.add(order)
    db.flush()
    return order


def get_all(db: Session) -> list[Order]:
    statement = (
        select(Order)
        .options(selectinload(Order.items))
        .order_by(Order.id)
    )
    return list(db.scalars(statement))


def get_by_user_id(db: Session, user_id: int) -> list[Order]:
    statement = (
        select(Order)
        .options(selectinload(Order.items))
        .where(Order.user_id == user_id)
        .order_by(Order.id)
    )
    return list(db.scalars(statement))


def get_by_id(db: Session, order_id: int) -> Optional[Order]:
    statement = (
        select(Order)
        .options(selectinload(Order.items))
        .where(Order.id == order_id)
    )
    return db.scalar(statement)
