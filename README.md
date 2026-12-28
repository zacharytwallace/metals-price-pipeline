# Gold and silver price pipeline

A daily pipeline that pulls gold and silver prices, loads them into Snowflake, and builds a tested table for comparing the two metals.

**Python · Snowflake · Airflow · dbt**

```mermaid
flowchart LR
    A[Yahoo Finance] --> B[Python: fetch prices]
    B --> C[(Bronze: raw prices)]
    C --> D[(Silver: days with both metals)]
    D --> E[(Gold: daily changes and ratio)]
```

Airflow runs the load, then dbt, at 6 PM Eastern on weekdays.

![A successful run in Airflow](docs/airflow.png)

## What it does

| Layer | Table | What happens |
|---|---|---|
| Bronze | `BRONZE.PRICES` | Prices exactly as the source sent them, one row per metal per day |
| Silver | `SILVER.SILVER_PRICES` | Keeps only the days that have both metals |
| Gold | `GOLD.GOLD_DAILY_METALS` | One row per day: both prices, daily percent change, and the gold-to-silver ratio |

The first backfill loaded 3,009 rows covering January 2021 to December 2026.

## Design decisions

**Loads are safe to run again.** The load uses `MERGE` on date and metal, so reloading a day updates it instead of duplicating it. Backfills use the same script with an earlier start date.

**Every run reloads the last 7 days.** If a run fails or the source corrects a price, the next run picks it up.

**Each step has only the access it needs.** The loader can write to one table. dbt can read that table and build its own schemas. Both sign in with a key pair, so there is no password in the code.

**Airflow has its own environment.** Its dependencies stay separate from the pipeline's.

## A data problem I found

After the first backfill, gold had one more row than silver. The extra row was November 23, 2023, which was Thanksgiving. U.S. markets have no regular close that day, so it is most likely a stray row from the source.

I kept it in bronze, since that layer should match what the source sent. Silver filters it out, and a dbt test warns whenever a day has only one metal.

## Tests

`dbt build` runs 11 tests. They check for missing values, unexpected metals, duplicate rows, and days with only one metal. The last one is set to warn, and it currently flags that Thanksgiving row.

## What's in here

| Folder | Contents |
|---|---|
| `src/` | Python that fetches prices and loads them |
| `dags/` | The Airflow job |
| `dbt/` | Silver and gold models, plus tests |
| `snowflake/` | Setup script for the warehouse, table, roles and user |

## Run it yourself

You need Python 3.13 and a Snowflake account.

1. Create a key pair:

   ```bash
   mkdir -p ~/.snowflake && cd ~/.snowflake
   openssl genrsa 2048 | openssl pkcs8 -topk8 -inform PEM -out metals_key.p8 -nocrypt
   chmod 600 metals_key.p8
   openssl rsa -in metals_key.p8 -pubout -out metals_key.pub
   ```

2. Put your public key in `snowflake/setup.sql` and run it in Snowflake.

3. Install and configure:

   ```bash
   python3.13 -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env   # then add your account name
   ```

4. Load prices and build the tables:

   ```bash
   python src/load_bronze.py 2021-01-01 2026-12-28
   set -a; source .env; set +a
   dbt build --project-dir dbt --profiles-dir dbt
   ```

5. To schedule it, install Airflow in a separate environment and point `AIRFLOW__CORE__DAGS_FOLDER` at the `dags` folder.

## Limits

- Airflow runs on my own machine, so this is a working project and not a production deployment.
- Prices come from Yahoo Finance through `yfinance`, which is an unofficial source. The data itself isn't stored in this repo.

## Next

- Run the tests on every push with GitHub Actions
- Add a dashboard for the gold-to-silver ratio
