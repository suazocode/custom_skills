with payments as (

    select * from {{ ref('stg_shop__payments') }}

),

totals as (

    select
        order_id,
        count(*) as payment_count,
        sum(payment_amount) as paid_amount
    from payments
    group by order_id

),

latest as (

    select
        order_id,
        payment_method
    from payments
    qualify row_number() over (
        partition by order_id
        order by paid_at desc, payment_id desc
    ) = 1

)

select
    totals.order_id,
    totals.payment_count,
    totals.paid_amount,
    latest.payment_method as latest_payment_method
from totals
left join latest on totals.order_id = latest.order_id
