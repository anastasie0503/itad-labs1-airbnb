from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

default_args = {
    'owner': 'anastasie0503',
    'depends_on_past': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    dag_id='dbt_build',
    default_args=default_args,
    description='Сборка dbt-моделей после загрузки raw-данных',
    schedule_interval='@daily',
    start_date=datetime(2026, 11, 3),
    catchup=False,
    tags=['dbt', 'lab-08'],
) as dag:

    wait_for_raw = BashOperator(
        task_id='wait_for_raw_listings',
        bash_command='test -f /opt/airflow/data/source/listings.csv || (echo "listings.csv not found" && exit 1)',
    )

    dbt_build = BashOperator(
        task_id='dbt_build',
        bash_command=(
            'chmod -R 777 /opt/airflow/project/dbt 2>/dev/null || true; '
            'cd /opt/airflow/project && '
            'dbt build --project-dir dbt --profiles-dir dbt '
            '--vars \'{"source_ingested_on": "2026-11-03"}\''
        ),
    )

    wait_for_raw >> dbt_build
