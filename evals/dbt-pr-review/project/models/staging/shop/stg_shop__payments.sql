select
    cast(id as integer) as payment_id,
    cast(order_id as integer) as order_id,
    cast(method as varchar) as payment_method,
    cast(amount as decimal(18, 2)) as payment_amount,
    cast(paid_at as timestamp) as paid_at
from {{ source('shop', 'raw_payments') }}
