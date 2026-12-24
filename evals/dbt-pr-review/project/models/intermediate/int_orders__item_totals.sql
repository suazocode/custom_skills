select
    order_id,
    count(*) as item_count,
    sum(quantity * unit_price_amount) as items_amount
from {{ ref('stg_shop__order_items') }}
group by order_id
