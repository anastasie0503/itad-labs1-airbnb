select
    neighbourhood_group,
    room_type,
    median(price) filter (where price > 0) as median_price
from {{ ref('listings') }}
where neighbourhood_group in ('Manhattan', 'Brooklyn')
group by 1, 2
order by 1, 2
