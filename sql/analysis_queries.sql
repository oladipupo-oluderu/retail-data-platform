-- Q1. Monthly revenue and change from the previous month
with monthly as (
    select
        date_trunc('month', d.full_date)::date as month,
        sum(f.net_revenue) as revenue
    from analytics.fact_order_items as f
    join analytics.dim_date as d on f.order_date_key = d.date_key
    where f.is_revenue
    group by 1
)
select
    month,
    revenue,
    lag(revenue) over (order by month) as prev_month_revenue,
    round(
        100.0 * (revenue - lag(revenue) over (order by month))
        / nullif(lag(revenue) over (order by month), 0), 1
    ) as pct_change
from monthly
order by month;
-- Interpretation: (write one line after you see the result)


-- Q2. Top 5 products by revenue within each category
with product_revenue as (
    select
        p.product_key,
        p.category_name,
        p.product_name,
        sum(f.net_revenue) as revenue
    from analytics.fact_order_items as f
    join analytics.dim_product as p on f.product_key = p.product_key
    where f.is_revenue
    group by 1, 2, 3
),
ranked as (
    select
        *,
        rank() over (partition by category_name order by revenue desc) as rnk
    from product_revenue
)
select category_name, rnk, product_name, revenue
from ranked
where rnk <= 5
order by category_name, rnk;
-- Interpretation: (write one line after you see the result)


-- Q3. Customer lifetime value and tier (Gold, Silver, Bronze)
with ltv as (
    select
        c.customer_key,
        c.first_name,
        c.last_name,
        coalesce(sum(f.net_revenue) filter (where f.is_revenue), 0) as lifetime_value
    from analytics.dim_customer as c
    left join analytics.fact_order_items as f on c.customer_key = f.customer_key
    group by 1, 2, 3
)
select
    customer_key,
    first_name,
    last_name,
    lifetime_value,
    case ntile(3) over (order by lifetime_value desc)
        when 1 then 'Gold'
        when 2 then 'Silver'
        else 'Bronze'
    end as tier
from ltv
order by lifetime_value desc;
-- Interpretation: (write one line after you see the result)


-- Q4. Payment success rate by payment method
select
    payment_method,
    count(*) as attempts,
    count(*) filter (where payment_status = 'successful') as successful,
    round(
        100.0 * count(*) filter (where payment_status = 'successful') / count(*), 1
    ) as success_rate_pct
from analytics.fact_payments
group by payment_method
order by success_rate_pct desc;
-- Interpretation: (write one line after you see the result)


-- Q5. New vs returning customers each month
with customer_months as (
    select
        f.customer_key,
        date_trunc('month', d.full_date)::date as month
    from analytics.fact_order_items as f
    join analytics.dim_date as d on f.order_date_key = d.date_key
    group by 1, 2
),
first_month as (
    select customer_key, min(month) as first_month
    from customer_months
    group by 1
)
select
    cm.month,
    count(*) filter (where cm.month = fm.first_month) as new_customers,
    count(*) filter (where cm.month > fm.first_month) as returning_customers
from customer_months as cm
join first_month as fm on cm.customer_key = fm.customer_key
group by cm.month
order by cm.month;


-- Q1 Interpretation: Monthly revenue grew from about 3.2M in February to a peak of 8.9M in October (+17.6%); the 28.8% drop in November is misleading because the source data only runs to 23 November, so the month is incomplete.

-- Q2 Interpretation: Smart Watch (4.39M, Electronics) is the best-selling product overall, and category leaders range from 4.39M down to 579K for Paperback Novel in Books & Stationery, with Electronics' leader earning about 1.7 times its runner-up (Bluetooth Speaker).

-- Q3 Interpretation: Lifetime value ranges from 0 to 639K: Gold customers (top 100) each have at least 237K, Silver covers about 133K to 235K, Bronze is below 133K, and 4 customers have no revenue at all; the top customer, Adebayo Abubakar, includes orders placed under his merged duplicate ID.

-- Q4 Interpretation: Success rates sit in a narrow 75-80% band, with pay_on_delivery (79.5%) and bank_transfer (79.4%) highest and card lowest (75.0%); pending and refunded attempts count as not successful.

-- Q5 Interpretation: New customers fall from 55 in February to 11 in November while returning customers rise to 108 in October, so returning customers have outnumbered new ones since April and drive most of the growth.

