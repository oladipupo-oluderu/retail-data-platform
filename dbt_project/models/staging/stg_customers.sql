with cleaned as (

    select
        customer_id,
        initcap(trim(first_name)) as first_name,
        initcap(trim(last_name)) as last_name,
        lower(trim(email)) as email,
        trim(phone) as phone,
        signup_date,
        is_active,
        created_at,
        updated_at
    from {{ source('shop_raw', 'customers') }}

)

select
    *,
    min(customer_id) over (
        partition by coalesce(email, customer_id::text)
    ) as canonical_customer_id
from cleaned