# Online Retail Data Platform

This project is an end-to-end data pipeline that copies an online shop's PostgreSQL data into a warehouse, cleans it into a star schema with dbt, and answers five business questions with SQL. This is part the requirement for certification for The Incubator Hub, DSA 2.0 Data Engineering course.

## Architecture

```mermaid
flowchart LR
    A["Supabase PostgreSQL<br/>schema shop (read-only)"] -->|"Python extract and load<br/>full and incremental"| B[("staging schema<br/>raw copies")]
    B -->|dbt| C[("analytics_staging<br/>clean views")]
    C -->|dbt| D[("analytics schema<br/>star schema")]
    D --> E["SQL analysis"]
```

The source database is only ever read. All writes go to my own local warehouse (`retail_dw`).

## Data model

[Paste the mermaid ERD block from docs/warehouse_erd.md here]

**Grain.** One row in `fact_order_items` is one product line within one order. One row in `fact_payments` is one payment attempt.

**Design decision.** Revenue is calculated from line items, not from `orders.total_amount`, because 7 stored totals did not match their line items. `is_revenue` is true for orders with status `completed`, `shipped` or `processing`.

Full ERD: `docs/warehouse_erd.md`.

## Extract and load: Python (chosen option)

I chose Python for full control over chunking, retries and logging.

- **Full load** for small tables: categories, customers, addresses, products.
- **Incremental load** for orders, payments and order_items, using `updated_at` and a watermark saved in `staging.etl_watermark`.
- **No duplicates on re-run:** staging tables have primary keys and loads are upserts (`INSERT ... ON CONFLICT`).
- **Chunked reads:** large tables are streamed in chunks of 500 rows.
- **Retries:** connection failures are retried 3 times with a growing wait; a 10-second connection timeout stops a dead server from hanging the run. Wrong credentials are not retried.
- **Safe extract window:** incremental reads are capped at `updated_at <= now()`, because 15 order items had future timestamps that would otherwise push the watermark forward and block new rows.
- **Atomic per table:** the data and its watermark are saved in one transaction.

## Setup

1. `git clone <your-repo-url>` and `cd retail-data-platform`
2. `python3 -m venv .venv && source .venv/bin/activate`
3. `pip install -r requirements.txt`
4. `cp .env.example .env` and fill in the values (never commit `.env`)
5. Create a local database named `retail_dw`, then run `sql/warehouse_ddl.sql` on it

## How to run

**1. Extract and load**

```bash
python src/main.py
```

**2. Transform with dbt**

```bash
cd dbt_project
set -a; source ../.env; set +a
dbt seed --profiles-dir .
dbt run --profiles-dir .
dbt test --profiles-dir .
dbt docs generate --profiles-dir .
```

**3. Analysis:** run the queries in `sql/analysis_queries.sql` against the `analytics` schema.

## dbt project

- **Sources:** the 7 raw tables in `staging`.
- **Staging models** (`stg_*`): clean and standardize each table (case, statuses, duplicate customers, flags for bad rows).
- **Marts:** `dim_customer`, `dim_product`, `dim_date`, `fact_order_items` (incremental), `fact_payments`.
- **Seed:** `state_region.csv` maps each state to its region.
- **Tests:** [N] tests (`unique`, `not_null`, `relationships`, `accepted_values` and a custom test), all passing.

Lineage graph: `docs/lineage_graph.png`.

## Run records

Every run is logged to `logs/pipeline.log` (start, end, rows read, rows loaded, errors). Sample:

```
=== pipeline run finished in 12.2s | rows: categories=8, customers=310, addresses=465, products=48, orders=10, payments=10, order_items=10 ===
```

## If a run fails

Open `logs/pipeline.log` and search for `ERROR` or `attempt`. Each failed connection attempt is logged, and the run stops with a clear `FAILED` line after the third. Re-running is safe: the watermark only moves when a table loads successfully, and upserts cannot create duplicates. A recorded failure and recovery is in `docs/failure_demo.md`.

## Data quality

I found and handled 12 issues in the source data (inconsistent status labels, 10 duplicate customers, negative quantities, wrong order totals, future-dated orders and others). See `docs/data_quality.md`.

## Analysis results

| Question | Finding |
| --- | --- |
| Monthly revenue | Monthly revenue grew from about 3.2M in February to a peak of 8.9M in October (+17.6%); the 28.8% drop in November is misleading because the source data only runs to 23 November, so the month is incomplete. |
| Top products per category | Smart Watch (4.39M, Electronics) is the best-selling product overall, and category leaders range from 4.39M down to 579K for Paperback Novel in Books & Stationery, with Electronics' leader earning about 1.7 times its runner-up (Bluetooth Speaker). |
| Customer lifetime value | Lifetime value ranges from 0 to 639K: Gold customers (top 100) each have at least 237K, Silver covers about 133K to 235K, Bronze is below 133K, and 4 customers have no revenue at all; the top customer, Adebayo Abubakar, includes orders placed under his merged duplicate ID. |
| Payment success rate | Success rates sit in a narrow 75-80% band, with pay_on_delivery (79.5%) and bank_transfer (79.4%) highest and card lowest (75.0%); pending and refunded attempts count as not successful. |
| New vs returning customers |New customers fall from 55 in February to 11 in November while returning customers rise to 108 in October, so returning customers have outnumbered new ones since April and drive most of the growth. |
