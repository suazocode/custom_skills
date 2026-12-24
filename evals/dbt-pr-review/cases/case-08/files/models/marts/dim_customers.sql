with customers as (

    select * from {{ ref('stg_shop__customers') }}

),

order_counts as (

    select
        customer_id,
        count(*) as order_count
    from {{ ref('stg_shop__orders') }}
    group by customer_id

)

select
    customers.customer_id,
    customers.customer_name,
    customers.country_code,
    customers.is_active,
    customers.created_at,
    coalesce(order_counts.order_count, 0) as order_count
from customers
left join order_counts on customers.customer_id = order_counts.customer_id
