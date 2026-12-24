with customers as (

    select * from {{ ref('stg_shop__customers') }}

),

orders as (

    select * from {{ ref('stg_shop__orders') }}

)

select
    customers.customer_id,
    customers.customer_name,
    customers.country_code,
    customers.is_active,
    customers.created_at,
    count(orders.order_id) as order_count
from customers
left join orders on customers.customer_id = orders.customer_id
where orders.order_status <> 'cancelled'
group by
    customers.customer_id,
    customers.customer_name,
    customers.country_code,
    customers.is_active,
    customers.created_at
