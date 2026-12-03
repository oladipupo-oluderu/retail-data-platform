# Warehouse ERD (analytics schema)

```mermaid
erDiagram
    DIM_CUSTOMER ||--o{ FACT_ORDER_ITEMS : "buys"
    DIM_PRODUCT ||--o{ FACT_ORDER_ITEMS : "sold as"
    DIM_DATE ||--o{ FACT_ORDER_ITEMS : "ordered on"
    DIM_CUSTOMER ||--o{ FACT_PAYMENTS : "pays"
    DIM_DATE ||--o{ FACT_PAYMENTS : "paid on"

    DIM_CUSTOMER {
        bigint customer_key PK
        bigint customer_id
        text first_name
        text last_name
        text email
        text phone
        date signup_date
        text city
        text state
        text region
    }
    DIM_PRODUCT {
        bigint product_key PK
        bigint product_id
        text sku
        text product_name
        text category_name
        numeric unit_price
        numeric cost_price
    }
    DIM_DATE {
        int date_key PK
        date full_date
        int year
        int quarter
        int month
        text month_name
        int day_of_week
        boolean is_weekend
    }
    FACT_ORDER_ITEMS {
        bigint order_item_id PK
        bigint order_id
        bigint customer_key FK
        bigint product_key FK
        int order_date_key FK
        text order_status
        boolean is_revenue
        int quantity
        numeric unit_price
        numeric discount_pct
        numeric net_revenue
        numeric cost_amount
        timestamptz updated_at
    }
    FACT_PAYMENTS {
        bigint payment_id PK
        bigint order_id
        bigint customer_key FK
        int paid_date_key FK
        text payment_method
        text payment_status
        numeric amount
    }
```

## Grain
One row in `fact_order_items` = one product line within one order.
One row in `fact_payments` = one payment attempt for an order.

## Design decisions
- Revenue is calculated from line items, not from `orders.total_amount`, because 7 stored totals were wrong.
- `is_revenue` is true for orders with status `completed`, `shipped` or `processing`, so the revenue rule lives in one place.

- `fact_order_items` is an incremental dbt model. Its `updated_at` is the later of the order item's and its order's `updated_at`, so a status change on an order refreshes its rows.