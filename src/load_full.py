import pandas as pd
from sqlalchemy import text

from db import source_engine, warehouse_engine
from logger import get_logger

log = get_logger()

FULL_LOAD_TABLES = ["categories", "customers", "addresses", "products"]


def full_load(table, src, dw):
    log.info(f"{table}: full load start")
    with src.connect() as conn:
        df = pd.read_sql(text(f"select * from shop.{table}"), conn)

    with dw.begin() as conn:
        conn.execute(text(f"truncate table staging.{table}"))
        df.to_sql(table, conn, schema="staging", if_exists="append", index=False)

    log.info(f"{table}: full load done, rows read = {len(df)}, rows loaded = {len(df)}")
    return len(df)


if __name__ == "__main__":
    src, dw = source_engine(), warehouse_engine()
    for t in FULL_LOAD_TABLES:
        full_load(t, src, dw)