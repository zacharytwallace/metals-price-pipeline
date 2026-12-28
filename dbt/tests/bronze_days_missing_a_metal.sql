{{ config(severity='warn') }}

select price_date
from {{ source('bronze', 'prices') }}
group by price_date
having count(distinct metal) < 2
