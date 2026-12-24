with orders as (

    select * from {{ ref('stg_shop__orders') }}

),

order_items as (

    select * from {{ ref('stg_shop__order_items') }}

),

payments as (

    select * from {{ ref('stg_shop__payments') }}

)

select
    orders.order_id,
    coalesce(sum(order_items.quantity * order_items.unit_price_amount), 0) as items_amount,
    coalesce(sum(payments.payment_amount), 0) as paid_amount
from orders
left join order_items on orders.order_id = order_items.order_id
left join payments on orders.order_id = payments.order_id
group by orders.order_id
