from sqlalchemy import text
from db import source_engine

queries = [
    # the 10 duplicated emails, with the full customer rows
    "select customer_id, first_name, last_name, email, phone, signup_date from shop.customers "
    "where lower(email) in (select lower(email) from shop.customers where email is not null "
    "group by 1 having count(*) > 1) order by lower(email), customer_id",
    # the 5 bad order items
    "select * from shop.order_items where quantity <= 0 or unit_price <= 0 or discount_pct < 0 or discount_pct > 100",
    # the 7 orders whose total doesn't match their items
    "select o.order_id, o.total_amount, round(i.s, 2) as items_sum from shop.orders o "
    "join (select order_id, sum(quantity*unit_price*(1-discount_pct/100.0)) as s from shop.order_items group by order_id) i "
    "using (order_id) where abs(o.total_amount - i.s) > 0.01",
]

with source_engine().connect() as conn:
    for q in queries:
        print("\n", q[:70], "...")
        for row in conn.execute(text(q)):
            print("  ", row)


from sqlalchemy import text
from db import source_engine

queries = [
    # do orders point at the duplicate customer IDs?
    "select customer_id, count(*) from shop.orders where customer_id between 301 and 310 group by 1 order by 1",
    # any dates in the future?
    "select 'orders' as t, count(*) from shop.orders where order_date > now() "
    "union all select 'order_items', count(*) from shop.order_items where created_at > now()",
]

with source_engine().connect() as conn:
    for q in queries:
        print("\n", q[:70], "...")
        for row in conn.execute(text(q)):
            print("  ", row)            