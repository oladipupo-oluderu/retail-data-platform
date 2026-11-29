from sqlalchemy import text
from db import source_engine

q = """
select o.order_id, o.order_date, o.created_at,
       count(oi.order_item_id) as items,
       count(*) filter (where oi.created_at > now()) as future_items
from shop.orders o
left join shop.order_items oi using (order_id)
where o.order_date > now()
group by o.order_id, o.order_date, o.created_at
order by o.order_id
"""

with source_engine().connect() as conn:
    for row in conn.execute(text(q)):
        print(row)