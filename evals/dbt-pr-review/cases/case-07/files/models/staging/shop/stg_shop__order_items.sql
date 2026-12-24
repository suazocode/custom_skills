select
    cast(id as integer) as order_item_id,
    cast(order_id as integer) as order_id,
    cast(product as varchar) as product_name,
    cast(quantity as integer) as quantity,
    cast(unit_price as decimal(18, 2)) as unit_price_amount
from {{ source('shop', 'raw_order_items') }}
qualify row_number() over (
    partition by order_id, product
    order by id desc
) = 1
