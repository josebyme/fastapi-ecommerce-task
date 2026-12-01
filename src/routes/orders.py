from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.middlewares.auth import get_current_user
from src.models.user import User
from src.schemas.order import OrderCreate, OrderRead
from src.services import order as order_service


router = APIRouter(prefix='/orders', tags=['Orders'])


@router.post(
    '',
    response_model=OrderRead,
    status_code=status.HTTP_201_CREATED,
)
def create_order(
    payload: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> OrderRead:
    return order_service.create_order(db, payload, current_user)


@router.get('', response_model=list[OrderRead])
def get_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[OrderRead]:
    return order_service.list_orders(db, current_user)


@router.get('/{order_id}', response_model=OrderRead)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> OrderRead:
    return order_service.get_order(db, order_id, current_user)
