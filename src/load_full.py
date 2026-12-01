import pandas as pd
from sqlalchemy import text
from db import source_engine, warehouse_engine

FULL_LOAD_TABLES = ["categories", "customers", "addresses", "products",
                    "orders", "order_items", "payments"]

src = source_engine()
dw = warehouse_engine()

for t in FULL_LOAD_TABLES:
    with src.connect() as conn:
        df = pd.read_sql(text(f"select * from shop.{t}"), conn)

    with dw.begin() as conn:
        conn.execute(text(f"truncate table staging.{t}"))
        df.to_sql(t, conn, schema="staging", if_exists="append", index=False)

    print(f"{t}: loaded {len(df)} rows")