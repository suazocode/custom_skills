select
    order_id,
    count(*) as payment_count,
    sum(payment_amount) as paid_amount
from {{ ref('stg_shop__payments') }}
group by order_id
