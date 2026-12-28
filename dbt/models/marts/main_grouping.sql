select
    neighbourhood_group,
    count(id) as total_listings,
    round(100.0 * count(id) / nullif((select count(id) from {{ ref('listings') }}), 0), 2) as pct_of_total,
    median(price) filter (where price > 0) as median_price,
    quantile_cont(price, 0.75) filter (where price > 0) - quantile_cont(price, 0.25) filter (where price > 0) as iqr_price,
    avg(availability_365) as avg_availability
from {{ ref('listings') }}
group by neighbourhood_group
order by total_listings desc
