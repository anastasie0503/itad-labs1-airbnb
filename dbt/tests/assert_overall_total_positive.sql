select *
from {{ ref('overall_total') }}
where total_listings <= 0
