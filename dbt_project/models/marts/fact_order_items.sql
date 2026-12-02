{{ config(materialized='incremental', unique_key='order_item_id') }}

with items as (

    select
        oi.order_item_id,
        oi.order_id,
        oi.product_id,
        oi.quantity,
        oi.unit_price,
        oi.discount_pct,
        o.canonical_customer_id,
        o.order_date,
        o.status as order_status,
        greatest(oi.updated_at, o.updated_at) as updated_at
    from {{ ref('stg_order_items') }} as oi
    join {{ ref('stg_orders') }} as o
        on oi.order_id = o.order_id
    where not o.is_future_dated
      and not oi.is_invalid_quantity
    {% if is_incremental() %}
      and greatest(oi.updated_at, o.updated_at) >= (select max(updated_at) from {{ this }})
    {% endif %}

)

select
    i.order_item_id,
    i.order_id,
    c.customer_key,
    p.product_key,
    to_char(i.order_date::date, 'YYYYMMDD')::int as order_date_key,
    i.order_status,
    (i.order_status in ('completed', 'shipped', 'processing')) as is_revenue,
    i.quantity,
    i.unit_price,
    i.discount_pct,
    round(i.quantity * i.unit_price * (1 - i.discount_pct / 100.0), 2) as net_revenue,
    i.quantity * p.cost_price as cost_amount,
    i.updated_at
from items as i
left join {{ ref('dim_customer') }} as c
    on i.canonical_customer_id = c.customer_id
left join {{ ref('dim_product') }} as p
    on i.product_id = p.product_id