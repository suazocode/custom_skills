with order_items as (

    select * from {{ ref('stg_shop__order_items') }}

),

orders as (

    select * from {{ ref('stg_shop__orders') }}

)

select
    order_items.order_item_id,
    order_items.order_id,
    orders.customer_id,
    orders.order_status,
    orders.ordered_at,
    order_items.product_name,
    order_items.quantity,
    order_items.unit_price_amount,
    order_items.quantity * order_items.unit_price_amount as line_amount
from order_items
inner join orders on order_items.order_id = orders.order_id
