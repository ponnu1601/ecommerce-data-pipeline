import sys
import os
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv
from prefect import flow, task, get_run_logger
from sklearn.ensemble import IsolationForest
import snowflake.connector

load_dotenv(dotenv_path=Path(__file__).parent.parent.parent / ".env")

def get_connection():
    return snowflake.connector.connect(
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        database=os.getenv("SNOWFLAKE_DATABASE"),
        schema=os.getenv("SNOWFLAKE_SCHEMA"),
        role=os.getenv("SNOWFLAKE_ROLE")
    )

@task
def fetch_daily_metrics():
    logger = get_run_logger()
    logger.info("Fetching daily metrics from fact_orders...")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            DATE(CREATED_AT) AS order_date,
            COUNT(*) AS order_count,
            SUM(REVENUE) AS daily_revenue
        FROM ECOMMERCE.MART.FACT_ORDERS
        GROUP BY DATE(CREATED_AT)
        ORDER BY order_date
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    df = pd.DataFrame(rows, columns=["order_date", "order_count", "daily_revenue"])
    logger.info(f"Fetched {len(df)} days of data")
    return df

@task
def detect_anomalies(df):
    logger = get_run_logger()
    logger.info("Running Isolation Forest anomaly detection...")
    anomalies = []
    for metric in ["order_count", "daily_revenue"]:
        model = IsolationForest(contamination=0.05, random_state=42)
        df[f"{metric}_anomaly"] = model.fit_predict(df[[metric]])
        flagged = df[df[f"{metric}_anomaly"] == -1]
        for _, row in flagged.iterrows():
            anomalies.append({
                "anomaly_date": row["order_date"],
                "metric": metric,
                "actual_value": row[metric],
                "severity": "high" if abs(row[metric] - df[metric].mean()) > 2 * df[metric].std() else "medium"
            })
    logger.info(f"Detected {len(anomalies)} anomalies")
    return anomalies

@task
def save_anomalies(anomalies):
    logger = get_run_logger()
    logger.info("Saving anomalies to Snowflake...")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ECOMMERCE.MART.ANOMALY_LOG (
            ANOMALY_DATE DATE,
            METRIC VARCHAR,
            ACTUAL_VALUE FLOAT,
            SEVERITY VARCHAR,
            CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("DELETE FROM ECOMMERCE.MART.ANOMALY_LOG")
    for a in anomalies:
        cursor.execute("""
            INSERT INTO ECOMMERCE.MART.ANOMALY_LOG
            (ANOMALY_DATE, METRIC, ACTUAL_VALUE, SEVERITY)
            VALUES (%s, %s, %s, %s)
        """, (a["anomaly_date"], a["metric"], a["actual_value"], a["severity"]))
    conn.commit()
    cursor.close()
    conn.close()
    logger.info(f"Saved {len(anomalies)} anomalies to ANOMALY_LOG")

@flow(name="anomaly_flow")
def anomaly_flow():
    logger = get_run_logger()
    logger.info("Starting anomaly detection flow...")
    df = fetch_daily_metrics()
    anomalies = detect_anomalies(df)
    save_anomalies(anomalies)
    logger.info("Anomaly detection flow complete")

if __name__ == "__main__":
    anomaly_flow()