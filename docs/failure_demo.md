# Failure and Recovery Demo

## What I did
Set `WAREHOUSE_DB_PORT=9999` in `.env` to simulate the warehouse being unreachable, then ran `python src/load_incremental.py`.

## What happened
The pipeline retried 3 times (waiting 5s, then 10s between attempts), logged each failure, and then stopped with an error:

(paste the 4 log lines from your grep here)

## Recovery
I restored the correct port and re-ran the script. It resumed from the saved watermark and loaded normally:

(paste the 'start' and 'done' log lines from the recovery run here)

## Why this is safe
Each table loads in one transaction, so the data and its watermark are saved together or not at all. Re-running after a failure cannot create duplicates, because loads are upserts on the primary key.