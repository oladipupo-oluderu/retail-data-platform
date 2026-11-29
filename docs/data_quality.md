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
| 6 | orders.status | Same status spelled three ways: `completed` (822), `Completed` (69), `COMPLETE` (68) | 137 of 1500 rows need fixing (959 are completed in total) | Lowercase all values and map `complete` to `completed` in `stg_orders` |
| 6 | customers | 10 duplicate customers: same email and phone, upper-case first name, IDs 301 to 310 | 10 of 310 | Deduplicate on lower(email), keep lowest customer_id, remap orders |
| 7 | customers.first_name, email | Inconsistent case (e.g. `ADEBAYO`, upper-case email) | 10+ rows | Initcap names, lowercase emails in `stg_customers` |
| 8 | order_items.quantity | Negative quantity (-1) | 5 of 3651 | Excluded from `fact_order_items` |
| 9 | orders.total_amount | Stored total is exactly 1,500 above the sum of items | 7 of 1500 | Revenue calculated from line items; total kept for reconciliation only |
| 10 | orders.customer_id | 33 orders placed under the 10 duplicate customer IDs (301 to 310) | 33 of 1500 | Remapped to the canonical customer ID in staging |
| 11 | orders.order_date | Future-dated orders | 6 of 1500 | To decide after inspection |
| 12 | order_items.created_at | Future-dated items | 15 of 3651 | To decide after inspection |

## Expected nulls (not defects)
- payments.paid_at: 302 nulls, matching failed and pending payments (to be confirmed)
- payments.transaction_ref: 85 nulls, matching pending payments (to be confirmed)

## Checked and clean
- addresses.country: all `Nigeria`
- payments.payment_method: 5 consistent values
- orders.status: other values (`shipped`, `processing`, `cancelled`, `pending`, `refunded`) are consistent
- payments.payment_method: 5 consistent values (`bank_transfer`, `ussd`, `pay_on_delivery`, `wallet`, `card`)
- payments.payment_status: 4 consistent values (`successful`, `failed`, `pending`, `refunded`)
- addresses.country: all `Nigeria` (465 of 465)
