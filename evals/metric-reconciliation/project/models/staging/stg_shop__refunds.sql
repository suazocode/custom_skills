select
    id as refund_id,
    order_id,
    cast(amount as decimal(18, 2)) as refund_amount,
    cast(refunded_at_utc as timestamp) as refunded_at
from {{ source('shop', 'raw_refunds') }}
