{{ config(materialized='external') }}

select
    id,
    neighbourhood_group,
    neighbourhood,
    room_type,
    price,
    minimum_nights,
    number_of_reviews,
    availability_365,
    case
        when price is null then true
        when price < 0 then true
        else false
    end as is_price_invalid
from {{ source('raw', 'listings') }}
