with customers as (

    select * from {{ ref('stg_customers') }}
    where customer_id = canonical_customer_id

),

addresses as (

    select
        c.canonical_customer_id as customer_id,
        a.city,
        a.state,
        row_number() over (
            partition by c.canonical_customer_id
            order by coalesce(a.is_default, false) desc, a.address_id
        ) as rn
    from {{ ref('stg_addresses') }} as a
    join {{ ref('stg_customers') }} as c
        on a.customer_id = c.customer_id

),

default_address as (

    select * from addresses where rn = 1

),

regions as (

    select * from {{ ref('state_region') }}

)

select
    row_number() over (order by c.customer_id) as customer_key,
    c.customer_id,
    c.first_name,
    c.last_name,
    c.email,
    c.phone,
    c.signup_date,
    a.city,
    a.state,
    coalesce(r.region, 'Unknown') as region
from customers as c
left join default_address as a on c.customer_id = a.customer_id
left join regions as r on lower(trim(a.state)) = lower(r.state)