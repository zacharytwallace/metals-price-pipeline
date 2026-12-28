-- The load should never create duplicates.
select price_date, metal
from {{ ref('silver_prices') }}
group by price_date, metal
having count(*) > 1
