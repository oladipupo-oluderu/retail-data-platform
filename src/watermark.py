from datetime import datetime, timezone
from sqlalchemy import text

EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)

def get_watermark(conn, table):
    value = conn.execute(
        text("select last_updated_at from staging.etl_watermark where table_name = :t"),
        {"t": table},
    ).scalar()
    return value or EPOCH

def set_watermark(conn, table, ts):
    conn.execute(
        text("""
            insert into staging.etl_watermark (table_name, last_updated_at, last_run_at)
            values (:t, :ts, now())
            on conflict (table_name) do update
            set last_updated_at = excluded.last_updated_at,
                last_run_at = now()
        """),
        {"t": table, "ts": ts},
    )

