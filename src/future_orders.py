from sqlalchemy import text
from db import source_engine

q = """
select order_id, customer_id, order_date, status, total_amount
from shop.orders
where order_date > now()
order by order_date
"""

with source_engine().connect() as conn:
    for row in conn.execute(text(q)):
        print(row)