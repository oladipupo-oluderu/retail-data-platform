select order_item_id
from {{ ref('fact_order_items') }}
where net_revenue < 0