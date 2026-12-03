# Online Retail Data Platform

A pipeline that copies an online shop's PostgreSQL data into a warehouse, cleans it into a star schema with dbt, and answers 5 business questions with SQL.

## Architecture
Source DB (Supabase, schema `shop`, read-only)
→ Python extract and load → `staging` schema (raw copies)
→ dbt → `analytics` schema (star schema)
→ SQL analysis

## Extract and load: Python (chosen option)
[Why you chose Python: more control, practice with chunking, retries and logging.]

- **Full load:** categories, customers, addresses, products (small tables).
- **Incremental load:** orders, payments, order_items, using `updated_at` and a saved watermark.
- **No duplicates:** staging tables have primary keys and loads are upserts (`INSERT ... ON CONFLICT`), so re-runs are safe.
- **Chunked reads:** `order_items` is read in chunks of 500 rows.
- **Retries:** connection failures are retried 3 times with a growing wait.

## Setup
1. `git clone <your-repo-url>` and `cd retail-data-platform`
2. `python3 -m venv .venv && source .venv/bin/activate`
3. `pip install -r requirements.txt`
4. `cp .env.example .env`, then fill in the values
5. Create the `retail_dw` database, then run `sql/warehouse_ddl.sql`

## How to run
```
python src/main.py
```

## Run records
Every run is logged to `logs/pipeline.log` (start, end, rows read and loaded, errors). Sample:
=== pipeline run finished in 12.2s | rows: categories=8, customers=310, addresses=465, products=48, orders=10, payments=10, order_items=10 ===

```
[paste your 'pipeline run finished' line here]
```

## If a run fails
Look in `logs/pipeline.log`. The failure demo is in `docs/failure_demo.md`.

## Docs
- Warehouse ERD: `docs/warehouse_erd.md`
- Data quality report: `docs/data_quality.md`