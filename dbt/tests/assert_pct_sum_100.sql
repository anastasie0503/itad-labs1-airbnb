select
    sum(pct_of_total) as total_pct
from {{ ref('main_grouping') }}
having abs(sum(pct_of_total) - 100.0) > 0.01
