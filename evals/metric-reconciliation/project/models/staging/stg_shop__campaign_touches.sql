select order_id, campaign as campaign_name
from {{ source('shop', 'raw_campaign_touches') }}
