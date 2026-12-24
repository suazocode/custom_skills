select
    cast(date_trunc('month', orders.ordered_at) as date) as sales_month,
    customers.region_name,
    sum(orders.order_amount) as sales_amount
from {{ ref('stg_shop__orders') }} as orders
left join {{ ref('stg_shop__customers') }} as customers
    on orders.customer_id = customers.customer_id
where orders.order_status = 'completed'
group by 1, 2
