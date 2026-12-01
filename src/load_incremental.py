from sqlalchemy import MetaData, Table, func, text
from sqlalchemy.dialects.postgresql import insert

from db import source_engine, warehouse_engine
from logger import get_logger
from retry_utils import call_with_retries
from watermark import get_watermark, set_watermark

log = get_logger()

INCREMENTAL_TABLES = {
    "orders": "order_id",
    "payments": "payment_id",
    "order_items": "order_item_id",
}
CHUNK_SIZE = 500

def incremental_load(table, pk, src, dw):
    staging = Table(table, MetaData(), schema="staging", autoload_with=dw)
def incremental_load(table, pk, src, dw):
    staging = Table(table, MetaData(), schema="staging", autoload_with=dw)
    rows_read = 0
    newest = None

    with dw.begin() as dw_conn:
        watermark = get_watermark(dw_conn, table)
        log.info(f"{table}: start, watermark = {watermark}")

        with src.connect() as src_conn:
            result = src_conn.execution_options(stream_results=True).execute(
                text(
                    f"select * from shop.{table} "
                    "where updated_at >= :wm and updated_at <= now() "
                    "order by updated_at"
                ),
                {"wm": watermark},
            )
            while True:
                rows = result.fetchmany(CHUNK_SIZE)
                if not rows:
                    break
                records = [dict(r._mapping) for r in rows]

                stmt = insert(staging).values(records)
                updates = {
                    c.name: stmt.excluded[c.name]
                    for c in staging.columns
                    if c.name not in (pk, "_loaded_at")
                }
                updates["_loaded_at"] = func.now()
                dw_conn.execute(
                    stmt.on_conflict_do_update(index_elements=[pk], set_=updates)
                )

                rows_read += len(records)
                newest = records[-1]["updated_at"]

        if newest is not None:
            set_watermark(dw_conn, table, newest)

    log.info(f"{table}: done, rows read = {rows_read}, rows upserted = {rows_read}, new watermark = {newest}")
    return rows_read


if __name__ == "__main__":
    src, dw = source_engine(), warehouse_engine()
    for table, pk in INCREMENTAL_TABLES.items():
        try:
            call_with_retries(incremental_load, table, pk, src, dw)
        except Exception:
            log.exception(f"{table}: FAILED")
            raise
        