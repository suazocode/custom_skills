select
    cast(date_trunc('month', orders.ordered_at) as date) as sales_month,
    orders.channel,
    sum(orders.order_amount) as sales_amount
from {{ ref('stg_shop__orders') }} as orders
inner join {{ ref('stg_shop__campaign_touches') }} as touches
    on orders.order_id = touches.order_id
where orders.order_status = 'completed'
group by 1, 2
