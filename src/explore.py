from sqlalchemy import text
from db import source_engine

TABLES = ["categories", "customers", "addresses", "products",
          "orders", "order_items", "payments"]

with source_engine().connect() as conn:
    for t in TABLES:
        n = conn.execute(text(f"select count(*) from shop.{t}")).scalar()
        print(f"{t}: {n} rows")