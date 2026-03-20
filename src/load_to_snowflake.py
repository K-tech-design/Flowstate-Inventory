import snowflake.connector
import pandas as pd
import sys
import os
from snowflake.connector.pandas_tools import write_pandas

from src.utils.exception import CustomException
from src.utils.logger import logging
from dotenv import load_dotenv


# Load environment variables
load_dotenv(dotenv_path=".env")


def load_data_to_snowflake(csv_path="data/btc_data.csv", table_name="CRYPTO_PRICES"):
    try:
        logging.info("Starting Snowflake data load process")

        # -----------------------
        # READ ENV VARIABLES
        # -----------------------
        user = os.getenv("SNOWFLAKE_USER")
        password = os.getenv("SNOWFLAKE_PASSWORD")
        account = os.getenv("SNOWFLAKE_ACCOUNT")
        warehouse = os.getenv("SNOWFLAKE_WAREHOUSE")
        database = os.getenv("SNOWFLAKE_DATABASE")
        schema = os.getenv("SNOWFLAKE_SCHEMA")

        if not all([user, password, account, warehouse, database, schema]):
            raise ValueError("Missing one or more environment variables")

        logging.info("Environment variables loaded")

        # -----------------------
        # CONNECT TO SNOWFLAKE
        # -----------------------
        logging.info("Connecting to Snowflake")

        conn = snowflake.connector.connect(
            user=user,
            password=password,
            account=account,
            warehouse=warehouse,
            database=database,
            schema=schema
        )

        logging.info("Connected to Snowflake")

        # -----------------------
        # CHECK FILE
        # -----------------------
        if not os.path.exists(csv_path):
            raise FileNotFoundError(f"{csv_path} does not exist")

        logging.info(f"Reading file: {csv_path}")

        # -----------------------
        # READ CSV (SPACE-SEPARATED, NO HEADER)
        # -----------------------
        df = pd.read_csv(csv_path)

        # Assign correct column names
        df.columns = [
            "open_time", "open", "high", "low", "close", "volume",
            "close_time", "qav", "num_trades",
            "taker_base_vol", "taker_quote_vol", "ignore"
        ]

        logging.info("Columns assigned correctly")

        # -----------------------
        # DATA CLEANING
        # -----------------------
        df["open_time"] = pd.to_datetime(df["open_time"])
        df.columns = df.columns.str.upper()

        logging.info(f"Data loaded with {len(df)} rows")

        # -----------------------
        # LOAD TO SNOWFLAKE
        # -----------------------
        logging.info(f"Loading data into table: {table_name}")

        success, nchunks, nrows, _ = write_pandas(
            conn=conn,
            df=df,
            table_name=table_name.upper(),
            schema=schema,
            auto_create_table=True
        )

        if success:
            logging.info(f"Successfully loaded {nrows} rows in {nchunks} chunks")
        else:
            logging.warning("Data load may have failed")

        # -----------------------
        # CLOSE CONNECTION
        # -----------------------
        conn.close()
        logging.info("Snowflake connection closed")

    except Exception as e:
        logging.error("Error during Snowflake load process")
        raise CustomException(e, sys)


# -----------------------
# MAIN
# -----------------------
if __name__ == "__main__":
    load_data_to_snowflake()