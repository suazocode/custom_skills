select
    cast(ordered_at as date) as order_date,
    count(*) as order_count,
    sum(order_total_amount) as sales_amount
from {{ ref('fct_orders') }}
where order_status = 'completed'
group by cast(ordered_at as date)
