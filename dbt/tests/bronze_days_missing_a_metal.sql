{{ config(severity='warn') }}

-- Warns instead of failing: silver already filters these days out.
select price_date
from {{ source('bronze', 'prices') }}
group by price_date
having count(distinct metal) < 2
