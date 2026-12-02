select
    o.order_id,
    o.customer_id,
    coalesce(c.canonical_customer_id, o.customer_id) as canonical_customer_id,
    o.shipping_address_id,
    o.order_date,
    case lower(trim(o.status))
        when 'complete' then 'completed'
        else lower(trim(o.status))
    end as status,
    o.total_amount,
    (o.order_date > current_timestamp) as is_future_dated,
    o.created_at,
    o.updated_at
from {{ source('shop_raw', 'orders') }} as o
left join {{ ref('stg_customers') }} as c
    on o.customer_id = c.customer_id