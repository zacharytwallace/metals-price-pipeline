"""Load gold and silver prices into Snowflake. Safe to run again for any dates."""

import argparse
import json
import os

import snowflake.connector
from dotenv import load_dotenv

from fetch_prices import fetch_prices

# Update a price that is already there, or add it if it is new.
MERGE_SQL = """
MERGE INTO METALS.BRONZE.PRICES AS t
USING (
    SELECT value:price_date::DATE          AS price_date,
           value:metal::STRING             AS metal,
           value:close_usd::NUMBER(12,4)   AS close_usd
    FROM TABLE(FLATTEN(INPUT => PARSE_JSON(%s)))
) AS s
ON t.price_date = s.price_date AND t.metal = s.metal
WHEN MATCHED THEN UPDATE SET
    close_usd = s.close_usd, loaded_at = CURRENT_TIMESTAMP()
WHEN NOT MATCHED THEN INSERT (price_date, metal, close_usd)
    VALUES (s.price_date, s.metal, s.close_usd)
"""


def load(start, end):
    rows = fetch_prices(start, end)
    load_dotenv()
    conn = snowflake.connector.connect(
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        user="METALS_SVC",
        private_key_file=os.path.expanduser("~/.snowflake/metals_key.p8"),
        role="METALS_LOADER",
        warehouse="METALS_WH",
    )
    try:
        result = conn.cursor().execute(MERGE_SQL, (json.dumps(rows),))
        inserted, updated = result.fetchone()
        print(f"{inserted} inserted, {updated} updated")
    finally:
        conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("start", help="first date to load, as YYYY-MM-DD")
    parser.add_argument("end", help="day after the last date to load, as YYYY-MM-DD")
    args = parser.parse_args()
    load(args.start, args.end)
