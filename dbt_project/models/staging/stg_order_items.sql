select
    order_item_id,
    order_id,
    product_id,
    quantity,
    unit_price,
    discount_pct,
    (quantity <= 0) as is_invalid_quantity,
    created_at,
    updated_at
from {{ source('shop_raw', 'order_items') }}