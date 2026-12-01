# Data Quality Report

## Summary
Source: Supabase `shop` schema. 7 tables explored on 2026-11-26. Scripts used: `src/explore.py`, `src/explore_nulls.py`, `src/messy_values.py`, `src/more_checks.py`, `src/inspect_issues.py`, `src/future_orders.py`.

## Data structure
| Table | Rows |
| --- | --- |
| categories | 8 |
| customers | 310 |
| addresses | 465 |
| products | 48 |
| orders | 1500 |
| order_items | 3651 |
| payments | 1583 |

## Issues found

| # | Table.column | Problem | Rows affected | How handled |
| --- | --- | --- | --- | --- |
| 1 | orders.status | Same status spelled three ways: `completed` (822), `Completed` (69), `COMPLETE` (68) | 137 of 1500 need fixing (959 completed in total) | Lowercase all values and map `complete` to `completed` in `stg_orders` |
| 2 | customers | 10 duplicate customers: same email, phone and surname as an existing customer; IDs 301 to 310 | 10 of 310 | Deduplicate on `coalesce(lower(trim(email)), customer_id)` so null-email customers are not merged; keep the lowest `customer_id` |
| 3 | orders.customer_id | 33 orders placed under the duplicate customer IDs (301 to 310) | 33 of 1500 | Remapped to the canonical customer ID in staging |
| 4 | customers.first_name, email | Inconsistent case (e.g. `ADEBAYO`, upper-case email) | 10 first names, 2 emails | Initcap names and lowercase emails in `stg_customers` |
| 5 | order_items.quantity | Negative quantity (-1) on items 742, 1491, 2224, 2961, 3689 | 5 of 3651 | Excluded from `fact_order_items` |
| 6 | orders.total_amount | Stored total is exactly 1,500 above the sum of line items (orders 200, 400, 600, 800, 1000, 1200, 1400) | 7 of 1500 | Revenue calculated from line items; `total_amount` kept for reconciliation only |
| 7 | orders.order_date | 6 orders (IDs 250, 500, 750, 1000, 1250, 1500) share one impossible future timestamp, 2026-12-13 04:26:23; 5 are marked completed. `created_at` is also identical across them (2026-11-23), so the real date cannot be recovered | 6 of 1500 | Flagged `is_future_dated` in staging; excluded from fact table |
| 8 | order_items.created_at | All 15 line items of those 6 orders carry the same future timestamp | 15 of 3651 | Excluded with their parent orders |
| 9 | customers.email | Missing values | 15 of 310 | Keep rows, leave null |
| 10 | customers.phone | Missing values | 12 of 310 | Keep rows, leave null |
| 11 | addresses.postal_code | Always null | 465 of 465 | Dropped from the dimension |
| 12 | products.cost_price | Missing values | 5 of 48 | Keep rows; margin not computed for them |

## Expected nulls (not defects)
- payments.paid_at: 302 nulls = 217 failed + 85 pending payments (confirmed)
- payments.transaction_ref: 85 nulls = the 85 pending payments (confirmed)

## Checked and clean
- orders.status: other values (`shipped`, `processing`, `cancelled`, `pending`, `refunded`) are consistent
- payments.payment_method: 5 consistent values (`bank_transfer`, `ussd`, `pay_on_delivery`, `wallet`, `card`)
- payments.payment_status: 4 consistent values (`successful`, `failed`, `pending`, `refunded`)
- addresses.country: all `Nigeria` (465 of 465)
- products.sku: no duplicates
- products: no product has `cost_price` above `unit_price`
- order_items: no rows pointing to a missing order

# logger check
if __name__ == "__main__":
    log = get_logger()
    log.info("Logger works")
-(.venv) (base) user@USERs-MacBook-Pro retail-data-platform % python src/logger.py
-2026-11-30 23:01:40,939 | INFO | Logger works

# Watermark test block
if __name__ == "__main__":
 from db import warehouse_engine
 with warehouse_engine().begin() as conn:
    print(get_watermark(conn, "orders"))

-1970-01-01 00:00:00+00:00