with daily as (
    select
        price_date,
        max(case when metal = 'gold' then close_usd end) as gold_usd,
        max(case when metal = 'silver' then close_usd end) as silver_usd
    from {{ ref('silver_prices') }}
    group by price_date
)

select
    price_date,
    gold_usd,
    silver_usd,
    round(gold_usd / silver_usd, 2) as gold_silver_ratio,
    round(100 * (gold_usd / lag(gold_usd) over (order by price_date) - 1), 2) as gold_change_pct,
    round(100 * (silver_usd / lag(silver_usd) over (order by price_date) - 1), 2) as silver_change_pct
from daily
