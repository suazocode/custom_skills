select
    cast(date_trunc('month', cast(ordered_at_utc as timestamp)) as date) as sales_month,
    sum(cast(amount as decimal(18, 2))) as sales_amount
from {{ source('shop', 'raw_board_pack_sales') }}
group by 1
