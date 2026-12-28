"""Load new prices, then rebuild and test the dbt tables, every weekday at 6 PM Eastern."""

from datetime import timedelta
from pathlib import Path

import pendulum
from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

PROJECT = Path(__file__).resolve().parent.parent

with DAG(
    dag_id="metals_daily",
    schedule="0 18 * * 1-5",
    start_date=pendulum.datetime(2026, 12, 28, tz="America/New_York"),
    catchup=False,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=5)},
):
    # Reload the last 7 days so a missed run or a corrected price fixes itself.
    load_bronze = BashOperator(
        task_id="load_bronze",
        cwd=str(PROJECT),
        bash_command=(
            ".venv/bin/python src/load_bronze.py "
            "{{ macros.ds_add(dag_run.run_after | ds, -7) }} "
            "{{ macros.ds_add(dag_run.run_after | ds, 1) }}"
        ),
    )

    dbt_build = BashOperator(
        task_id="dbt_build",
        cwd=str(PROJECT),
        bash_command=(
            "set -a; source .env; set +a; "
            ".venv/bin/dbt build --project-dir dbt --profiles-dir dbt"
        ),
    )

    load_bronze >> dbt_build
