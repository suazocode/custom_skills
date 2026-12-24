select
    cast(date_trunc('month', ordered_at) as date) as sales_month,
    region_at_order as region_name,
    sum(order_amount) as sales_amount
from {{ ref('stg_shop__orders') }}
where order_status = 'completed'
group by 1, 2
