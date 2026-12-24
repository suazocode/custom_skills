select
    order_id,
    product_name
from {{ ref('stg_shop__order_items') }}
group by order_id, product_name
having count(*) > 1
