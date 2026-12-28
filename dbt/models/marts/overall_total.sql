select
    count(id) as total_listings,
    median(price) filter (where price > 0) as median_price,
    avg(availability_365) as avg_availability
from {{ ref('listings') }}
