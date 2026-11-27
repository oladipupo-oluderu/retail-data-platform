# Data Quality Report

## Summary
Source: Supabase `shop` schema. 7 tables explored on 2026-11-26.

## Data structure
categories: 8 rows
customers: 310 rows
addresses: 465 rows
products: 48 rows
orders: 1500 rows
order_items: 3651 rows
payments: 1583 rows


## Null data check
=== categories (8 rows) ===

=== customers (310 rows) ===
  email: 15 nulls
  phone: 12 nulls

=== addresses (465 rows) ===
  postal_code: 465 nulls

=== products (48 rows) ===
  cost_price: 5 nulls

=== orders (1500 rows) ===

=== order_items (3651 rows) ===

=== payments (1583 rows) ===
  transaction_ref: 85 nulls
  paid_at: 302 nulls


## Issues found

| # | Table.column | Problem | Rows affected | How handled |
| --- | --- | --- | --- | --- |
| 1 | orders.status | Inconsistent labels: `completed`, `Completed`, `COMPLETE` | 959 of 1500 | Lowercase and map `complete` to `completed` in `stg_orders` |
| 2 | customers.email | Missing values | 15 of 310 | Keep rows, leave null |
| 3 | customers.phone | Missing values | 12 of 310 | Keep rows, leave null |
| 4 | addresses.postal_code | Always null | 465 of 465 | Dropped from the dimension |
| 5 | products.cost_price | Missing values | 5 of 48 | Keep rows, margin not computed for them |

## Expected nulls (not defects)
- payments.paid_at: 302 nulls, matching failed and pending payments (to be confirmed)
- payments.transaction_ref: 85 nulls, matching pending payments (to be confirmed)

## Checked and clean
- addresses.country: all `Nigeria`
- payments.payment_method: 5 consistent values