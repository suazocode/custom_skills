select
    cast(id as integer) as customer_id,
    cast(name as varchar) as customer_name,
    cast(country as varchar) as country_code,
    cast(active as boolean) as is_active,
    cast(created_at as timestamp) as created_at
from {{ source('shop', 'raw_customers') }}
