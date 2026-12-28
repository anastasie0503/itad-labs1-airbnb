select
    price,
    availability_365
from {{ ref('listings') }}
where price > 0
