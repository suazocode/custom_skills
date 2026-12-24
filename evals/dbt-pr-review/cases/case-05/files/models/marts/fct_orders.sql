{{ config(materialized='incremental', unique_key='order_id') }}

with orders as (

    select * from {{ ref('stg_shop__orders') }}

    {% if is_incremental() %}
    where loaded_at >= (
        select coalesce(max(loaded_at), timestamp '1900-01-01') - interval 1 day
        from {{ this }}
    )
    {% endif %}

),

item_totals as (

    select * from {{ ref('int_orders__item_totals') }}

)

select
    orders.order_id,
    orders.customer_id,
    orders.order_status,
    orders.ordered_at,
    orders.shipping_amount,
    coalesce(item_totals.items_amount, 0) + orders.shipping_amount as order_total_amount,
    orders.loaded_at
from orders
left join item_totals on orders.order_id = item_totals.order_id
