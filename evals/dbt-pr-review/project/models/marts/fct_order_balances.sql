with orders as (

    select * from {{ ref('stg_shop__orders') }}

),

item_totals as (

    select * from {{ ref('int_orders__item_totals') }}

),

payment_totals as (

    select * from {{ ref('int_orders__payment_totals') }}

)

select
    orders.order_id,
    coalesce(item_totals.items_amount, 0) as items_amount,
    coalesce(payment_totals.paid_amount, 0) as paid_amount
from orders
left join item_totals on orders.order_id = item_totals.order_id
left join payment_totals on orders.order_id = payment_totals.order_id
