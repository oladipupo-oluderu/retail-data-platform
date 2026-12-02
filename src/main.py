import time

from db import source_engine, warehouse_engine
from load_full import FULL_LOAD_TABLES, full_load
from load_incremental import INCREMENTAL_TABLES, incremental_load
from logger import get_logger
from retry_utils import call_with_retries

log = get_logger()


def main():
    started = time.time()
    log.info("=== pipeline run started ===")
    src, dw = source_engine(), warehouse_engine()
    summary = {}

    try:
        for table in FULL_LOAD_TABLES:
            summary[table] = call_with_retries(full_load, table, src, dw)
        for table, pk in INCREMENTAL_TABLES.items():
            summary[table] = call_with_retries(incremental_load, table, pk, src, dw)
    except Exception:
        log.exception("=== pipeline run FAILED ===")
        raise SystemExit(1)
    finally:
        src.dispose()
        dw.dispose()

    elapsed = round(time.time() - started, 1)
    rows = ", ".join(f"{t}={n}" for t, n in summary.items())
    log.info(f"=== pipeline run finished in {elapsed}s | rows: {rows} ===")


if __name__ == "__main__":
    main()