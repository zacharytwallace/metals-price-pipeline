-- Keep only days that have both metals.
-- Thanksgiving 2023 has a stray gold row with no silver.
select
    price_date,
    metal,
    close_usd,
    loaded_at
from {{ source('bronze', 'prices') }}
where close_usd > 0
qualify count(*) over (partition by price_date) = 2
