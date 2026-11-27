from sqlalchemy import text
from db import source_engine

TABLES = ["categories", "customers", "addresses", "products",
          "orders", "order_items", "payments"]

with source_engine().connect() as conn:
    for t in TABLES:
        cols = conn.execute(text(
            "select column_name from information_schema.columns "
            "where table_schema = 'shop' and table_name = :t "
            "order by ordinal_position"), {"t": t}).scalars().all()

        total = conn.execute(text(f"select count(*) from shop.{t}")).scalar()
        print(f"\n=== {t} ({total} rows) ===")

        for c in cols:
            nulls = conn.execute(text(
                f'select count(*) from shop.{t} where "{c}" is null')).scalar()
            if nulls:
                print(f"  {c}: {nulls} nulls")