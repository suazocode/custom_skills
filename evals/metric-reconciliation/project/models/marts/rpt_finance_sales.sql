with sales as (

    select
        cast(date_trunc('month', ordered_at at time zone 'UTC' at time zone 'Europe/London') as date) as sales_month,
        order_amount as amount
    from {{ ref('stg_shop__orders') }}
    where order_status = 'completed'

),

refunds as (

    select
        cast(date_trunc('month', refunded_at at time zone 'UTC' at time zone 'Europe/London') as date) as sales_month,
        -refund_amount as amount
    from {{ ref('stg_shop__refunds') }}

),

movements as (

    select * from sales
    union all
    select * from refunds

)

select
    sales_month,
    sum(amount) as sales_amount
from movements
group by sales_month
