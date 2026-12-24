select
    cast(id as integer) as order_id,
    cast(customer_id as integer) as customer_id,
    cast(status as varchar) as order_status,
    cast(shipping as decimal(18, 2)) as shipping_amount,
    cast(ordered_at as timestamp) as ordered_at,
    cast(loaded_at as timestamp) as loaded_at
from {{ source('shop', 'raw_orders') }}
