select
    id,
    neighbourhood_group,
    neighbourhood,
    room_type,
    price,
    minimum_nights,
    number_of_reviews,
    availability_365,
    is_price_invalid
from {{ ref('stg_listings') }}
where not is_price_invalid
