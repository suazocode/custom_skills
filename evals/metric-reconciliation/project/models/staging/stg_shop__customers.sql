select id as customer_id, name as customer_name, region as region_name
from {{ source('shop', 'raw_customers') }}
