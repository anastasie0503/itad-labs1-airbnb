{{ config(materialized='external') }}

select
    id,
    neighbourhood_group,
    neighbourhood,
    room_type,
    price,
    availability_365,
    'negative_or_null_price' as quarantine_reason
from {{ source('raw', 'listings') }}
where price is null or price < 0
