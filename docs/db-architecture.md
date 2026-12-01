# Arquitectura de la base de datos

Estructura de la base de datos para usuarios, categorías, productos y órdenes. El
diagrama está descrito en [DBML](https://dbdiagram.io).

## Definición de tablas

```dbml
Table users {
  id int [pk, increment]
  email varchar(255) [unique, not null]
  hashed_password varchar(255) [not null]
  role varchar(50) [not null, default: 'user']
  created_at timestamp [not null, default: `now()`]

  Note: 'El registro asigna el rol user; el rol admin se promueve manualmente.'
}

Table categories {
  id int [pk, increment]
  name varchar(100) [unique, not null]
  description text
}

Table products {
  id int [pk, increment]
  category_id int [ref: > categories.id, not null]
  name varchar(255) [not null]
  description text
  price decimal(10, 2) [not null]
  stock int [not null, default: 0]
  is_active bool [not null, default: true]

  Indexes {
    (category_id)
  }

  Note: 'stock debe ser mayor o igual a cero.'
}

Table orders {
  id int [pk, increment]
  user_id int [ref: > users.id, not null]
  status varchar(50) [not null, default: 'pending']
  total_amount decimal(10, 2) [not null]
  created_at timestamp [not null, default: `now()`]

  Indexes {
    (user_id)
  }
}

Table order_items {
  id int [pk, increment]
  order_id int [ref: > orders.id, not null]
  product_id int [ref: > products.id, not null]
  quantity int [not null]
  unit_price decimal(10, 2) [not null]

  Indexes {
    (order_id, product_id) [unique]
    (order_id)
    (product_id)
  }

  Note: 'quantity debe ser mayor que cero.'
}
```

## Relaciones

- Un producto pertenece a una categoría.
- Una orden pertenece a un usuario y contiene uno o más artículos.
- Cada artículo de orden referencia un producto y conserva su precio al momento
  de la compra en `unit_price`.
- Un mismo producto no puede repetirse en una orden, por la restricción única
  `(order_id, product_id)`.

## Integridad y configuración

- `products.stock` tiene una restricción `CHECK` para impedir valores negativos.
- `order_items.quantity` tiene una restricción `CHECK` para exigir cantidades
  mayores que cero.
- Los modelos actuales no definen una restricción de base de datos para limitar
  `users.role` a `user` o `admin`; el registro asigna `user` y la promoción a
  `admin` se realiza manualmente, según la actividad.
- En desarrollo, `python -m src.db.init_db` crea las tablas que aún no existen.
  `create_all()` no modifica tablas existentes; los cambios evolutivos del
  esquema requieren migraciones, por ejemplo con Alembic.

