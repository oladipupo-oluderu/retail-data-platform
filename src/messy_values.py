from sqlalchemy import text
from db import source_engine

checks = [
    "select status, count(*) from shop.orders group by status order by 2 desc",
    "select payment_method, count(*) from shop.payments group by payment_method order by 2 desc",
    "select payment_status, count(*) from shop.payments group by payment_status order by 2 desc",
    "select country, count(*) from shop.addresses group by country order by 2 desc",
]

with source_engine().connect() as conn:
    for q in checks:
        print("\n", q)
        for row in conn.execute(text(q)):
            print("  ", row)



checks = [
    # duplicate customers by email (ignoring nulls)
    "select lower(email), count(*) from shop.customers where email is not null group by 1 having count(*) > 1",
    # duplicate products by sku
    "select sku, count(*) from shop.products group by sku having count(*) > 1",
    # bad quantities, prices and discounts
    "select count(*) from shop.order_items where quantity <= 0 or unit_price <= 0 or discount_pct < 0 or discount_pct > 100",
    # products selling below cost
    "select count(*) from shop.products where cost_price > unit_price",
    # do the null payment fields really match the statuses?
    "select payment_status, count(*) filter (where paid_at is null) as no_paid_at, count(*) filter (where transaction_ref is null) as no_ref from shop.payments group by payment_status",
    # orders whose total doesn't match the sum of their items
    "select count(*) from shop.orders o join (select order_id, sum(quantity*unit_price*(1-discount_pct/100.0)) as s from shop.order_items group by order_id) i using (order_id) where abs(o.total_amount - i.s) > 0.01",
    # items pointing to missing orders or products
    "select count(*) from shop.order_items oi left join shop.orders o using (order_id) where o.order_id is null",
]          


