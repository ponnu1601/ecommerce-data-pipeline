import sys
import os
from pathlib import Path
from prefect import flow, task, get_run_logger

# Add ingestion folder to path so we can import data_generator
sys.path.append(str(Path(__file__).parent.parent.parent / "ingestion"))

from data_generator import generate_orders
from ingestion import get_connection, load_orders

@task(retries=3, retry_delay_seconds=60)
def generate_orders_task():
    logger = get_run_logger()
    logger.info("Generating synthetic orders...")
    orders = generate_orders()
    logger.info(f"Generated {len(orders)} orders")
    return orders

@task(retries=3, retry_delay_seconds=60)
def load_orders_task(orders):
    logger = get_run_logger()
    logger.info("Loading orders into Snowflake RAW...")
    conn = get_connection()
    cursor = conn.cursor()
    load_orders(cursor, orders)
    conn.commit()
    cursor.close()
    conn.close()
    logger.info(f"Successfully loaded {len(orders)} orders into RAW_ORDERS")

@flow(name="ingestion_flow")
def ingestion_flow():
    logger = get_run_logger()
    logger.info("Starting daily ingestion flow...")
    orders = generate_orders_task()
    load_orders_task(orders)
    logger.info("Ingestion flow complete")

if __name__ == "__main__":
    ingestion_flow()