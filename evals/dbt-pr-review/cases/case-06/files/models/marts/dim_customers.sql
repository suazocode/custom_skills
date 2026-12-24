with customers as (

    select * from {{ ref('stg_shop__customers') }}

),

orders as (

    select * from {{ ref('stg_shop__orders') }}

),

completed_orders as (

    select
        customer_id,
        count(*) as completed_order_count
    from orders
    where order_status = 'completed'
    group by customer_id

)

select
    customers.customer_id,
    customers.customer_name,
    customers.country_code,
    customers.is_active,
    customers.created_at,
    count(orders.order_id) as order_count,
    coalesce(max(completed_orders.completed_order_count), 0) as completed_order_count
from customers
left join orders on customers.customer_id = orders.customer_id
left join completed_orders on customers.customer_id = completed_orders.customer_id
group by
    customers.customer_id,
    customers.customer_name,
    customers.country_code,
    customers.is_active,
    customers.created_at
