from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
import sys

sys.path.append("/opt/airflow")

from src.fetch_data import fetch_historical_data, save_data
from src.load_to_snowflake import load_data_to_snowflake


def fetch_task():
    df = fetch_historical_data()
    save_data(df)


def load_task():
    load_data_to_snowflake()


with DAG(
    dag_id="crypto_pipeline",
    start_date=datetime(2024, 1, 1),
    schedule_interval="@hourly",
    catchup=False
) as dag:

    fetch = PythonOperator(
        task_id="fetch_data",
        python_callable=fetch_task
    )

    load = PythonOperator(
        task_id="load_to_snowflake",
        python_callable=load_task
    )

    fetch >> load