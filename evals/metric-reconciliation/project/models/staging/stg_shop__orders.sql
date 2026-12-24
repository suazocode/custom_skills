select
    id as order_id,
    customer_id,
    status as order_status,
    channel,
    region_at_order,
    cast(ordered_at_utc as timestamp) as ordered_at,
    cast(amount as decimal(18, 2)) as order_amount
from {{ source('shop', 'raw_orders') }}
