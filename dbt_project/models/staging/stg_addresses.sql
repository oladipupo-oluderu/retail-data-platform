select
    address_id,
    customer_id,
    lower(trim(address_type)) as address_type,
    trim(address_line) as address_line,
    trim(city) as city,
    trim(state) as state,
    trim(country) as country,
    is_default,
    created_at,
    updated_at
from {{ source('shop_raw', 'addresses') }}