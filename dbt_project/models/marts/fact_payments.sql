select
    pay.payment_id,
    pay.order_id,
    c.customer_key,
    to_char(pay.paid_at::date, 'YYYYMMDD')::int as paid_date_key,
    pay.payment_method,
    pay.payment_status,
    pay.amount
from {{ ref('stg_payments') }} as pay
join {{ ref('stg_orders') }} as o
    on pay.order_id = o.order_id
left join {{ ref('dim_customer') }} as c
    on o.canonical_customer_id = c.customer_id
where not o.is_future_dated