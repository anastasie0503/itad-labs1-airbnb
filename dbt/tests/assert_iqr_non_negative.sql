select *
from {{ ref('main_grouping') }}
where iqr_price < 0
