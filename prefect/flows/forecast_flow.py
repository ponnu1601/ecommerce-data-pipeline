import os
import sys
import time
import pandas as pd
from datetime import datetime, date
from pathlib import Path
from dotenv import load_dotenv
from prophet import Prophet
import snowflake.connector
from prefect import flow, task

# Load .env
load_dotenv(Path(__file__).parent.parent.parent / ".env")

SNOWFLAKE_CONN = dict(
    account=os.getenv("SNOWFLAKE_ACCOUNT"),
    user=os.getenv("SNOWFLAKE_USER"),
    password=os.getenv("SNOWFLAKE_PASSWORD"),
    warehouse="ECOMMERCE_WH",
    database="ECOMMERCE",
    schema="MART",
    role="ECOMMERCE_ROLE",
)

MIN_DAYS = 14  # cold start threshold


# Shared helper 
def get_connection():
    return snowflake.connector.connect(**SNOWFLAKE_CONN)

# REVENUE FORECASTING

@task(name="fetch_daily_revenue")
def fetch_daily_revenue():
    """Pull daily revenue totals from fact_orders."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            DATE(ORDER_DATE)   AS ds,
            SUM(REVENUE)       AS y
        FROM ECOMMERCE.MART.FACT_ORDERS
        GROUP BY DATE(ORDER_DATE)
        ORDER BY ds
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    df = pd.DataFrame(rows, columns=["ds", "y"])
    df["ds"] = pd.to_datetime(df["ds"])
    print(f"[Revenue] Fetched {len(df)} days of revenue data")
    return df


@task(name="run_revenue_forecast")
def run_revenue_forecast(df: pd.DataFrame):
    """Fit Prophet on daily revenue and forecast 30 days ahead."""
    if len(df) < MIN_DAYS:
        print(f"[Revenue] Only {len(df)} days of data — minimum is {MIN_DAYS}. Skipping forecast.")
        return None

    model = Prophet(
        yearly_seasonality=False,   
        weekly_seasonality=True,   
        daily_seasonality=False,    
    )
    model.fit(df)

    future = model.make_future_dataframe(periods=30)
    forecast = model.predict(future)

    # keep only the future rows (not historical fitted values)
    forecast = forecast[forecast["ds"] > df["ds"].max()]
    result = forecast[["ds", "yhat", "yhat_lower", "yhat_upper"]].copy()

    # floor negative predictions at 0 — revenue can't be negative
    result["yhat"] = result["yhat"].clip(lower=0).round(2)
    result["yhat_lower"] = result["yhat_lower"].clip(lower=0).round(2)
    result["yhat_upper"] = result["yhat_upper"].clip(lower=0).round(2)

    print(f"[Revenue] Forecast complete — {len(result)} days predicted")
    return result


@task(name="save_revenue_forecast")
def save_revenue_forecast(forecast: pd.DataFrame):
    """Write revenue forecast to MART.FORECAST_REVENUE with run_date."""
    if forecast is None:
        print("[Revenue] Nothing to save — cold start check failed.")
        return

    conn = get_connection()
    cursor = conn.cursor()

    today = date.today()

    # Delete only today's forecast to avoid duplicates on reruns
    cursor.execute("DELETE FROM ECOMMERCE.MART.FORECAST_REVENUE WHERE RUN_DATE = %s", (today,))

    for _, row in forecast.iterrows():
        cursor.execute("""
            INSERT INTO ECOMMERCE.MART.FORECAST_REVENUE (ds, yhat, yhat_lower, yhat_upper, run_date)
            VALUES (%s, %s, %s, %s, %s)
        """, (row["ds"].date(), row["yhat"], row["yhat_lower"], row["yhat_upper"], today))

    conn.commit()
    cursor.close()
    conn.close()
    print(f"[Revenue] {len(forecast)} rows written to FORECAST_REVENUE with run_date={today}")


@flow(name="revenue_forecast_flow")
def revenue_forecast_flow():
    df = fetch_daily_revenue()
    forecast = run_revenue_forecast(df)
    save_revenue_forecast(forecast)

# DEMAND FORECASTING

@task(name="fetch_product_sales")
def fetch_product_sales():
    """Pull daily quantity sold per product from fact_orders."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            PRODUCT_ID,
            DATE(ORDER_DATE)   AS ds,
            SUM(QUANTITY)      AS y
        FROM ECOMMERCE.MART.FACT_ORDERS
        GROUP BY PRODUCT_ID, DATE(ORDER_DATE)
        ORDER BY PRODUCT_ID, ds
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    df = pd.DataFrame(rows, columns=["product_id", "ds", "y"])
    df["ds"] = pd.to_datetime(df["ds"])
    print(f"[Demand] Fetched {len(df)} product-day rows")
    return df


@task(name="run_demand_forecast")
def run_demand_forecast(df: pd.DataFrame):
    """Run Prophet separately for each product and collect 7-day forecasts."""
    product_ids = df["product_id"].unique()
    print(f"[Demand] Running forecasts for {len(product_ids)} products")

    all_forecasts = []
    total_start = time.time()

    for i, product_id in enumerate(product_ids, start=1):
        product_df = df[df["product_id"] == product_id][["ds", "y"]].copy()

        if len(product_df) < MIN_DAYS:
            print(f"[Demand] Product {i}/{len(product_ids)} (id={product_id}) — only {len(product_df)} days, skipping")
            continue

        t_start = time.time()

        model = Prophet(
            yearly_seasonality=False,
            weekly_seasonality=True,
            daily_seasonality=False,
        )
        model.fit(product_df)

        future = model.make_future_dataframe(periods=7)
        forecast = model.predict(future)

        # keep only the 7 future rows
        forecast = forecast[forecast["ds"] > product_df["ds"].max()]
        forecast = forecast[["ds", "yhat", "yhat_lower", "yhat_upper"]].copy()

        # floor negatives — quantity can't be negative
        forecast["yhat"] = forecast["yhat"].clip(lower=0).round(2)
        forecast["yhat_lower"] = forecast["yhat_lower"].clip(lower=0).round(2)
        forecast["yhat_upper"] = forecast["yhat_upper"].clip(lower=0).round(2)
        forecast["product_id"] = product_id

        all_forecasts.append(forecast)

        elapsed = time.time() - t_start
        print(f"[Demand] Product {i}/{len(product_ids)} (id={product_id}) — forecast complete in {elapsed:.1f}s")

    total_elapsed = time.time() - total_start
    print(f"[Demand] All {len(all_forecasts)} models complete in {total_elapsed:.1f}s")

    if not all_forecasts:
        return None

    return pd.concat(all_forecasts, ignore_index=True)


@task(name="save_demand_forecast")
def save_demand_forecast(forecast: pd.DataFrame):
    """Write demand forecast to MART.FORECAST_DEMAND."""
    if forecast is None:
        print("[Demand] Nothing to save — all products failed cold start check.")
        return

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM ECOMMERCE.MART.FORECAST_DEMAND")

    for _, row in forecast.iterrows():
        cursor.execute("""
            INSERT INTO ECOMMERCE.MART.FORECAST_DEMAND (product_id, ds, yhat, yhat_lower, yhat_upper)
            VALUES (%s, %s, %s, %s, %s)
        """, (row["product_id"], row["ds"].date(), row["yhat"], row["yhat_lower"], row["yhat_upper"]))

    conn.commit()
    cursor.close()
    conn.close()
    print(f"[Demand] {len(forecast)} rows written to FORECAST_DEMAND")


@flow(name="demand_forecast_flow")
def demand_forecast_flow():
    df = fetch_product_sales()
    forecast = run_demand_forecast(df)
    save_demand_forecast(forecast)

# COMBINED FLOW — called by deployments.py

@flow(name="forecast_flow")
def forecast_flow():
    revenue_forecast_flow()
    demand_forecast_flow()


if __name__ == "__main__":
    forecast_flow()