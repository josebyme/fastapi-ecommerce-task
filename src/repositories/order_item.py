from sqlalchemy.orm import Session

from src.models.order_item import OrderItem


def create_many(db: Session, items_data: list[dict]) -> list[OrderItem]:
    items = [OrderItem(**item_data) for item_data in items_data]
    db.add_all(items)
    db.flush()
    return items
