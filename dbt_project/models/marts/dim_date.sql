with bounds as (

    select
        min(order_date)::date as start_date,
        (date_trunc('year', max(order_date)) + interval '1 year' - interval '1 day')::date as end_date
    from {{ ref('stg_orders') }}
    where not is_future_dated

),

days as (

    select generate_series(start_date, end_date, interval '1 day')::date as full_date
    from bounds

)

select
    to_char(full_date, 'YYYYMMDD')::int as date_key,
    full_date,
    extract(year from full_date)::int as year,
    extract(quarter from full_date)::int as quarter,
    extract(month from full_date)::int as month,
    trim(to_char(full_date, 'Month')) as month_name,
    extract(isodow from full_date)::int as day_of_week,
    extract(isodow from full_date) in (6, 7) as is_weekend
from days