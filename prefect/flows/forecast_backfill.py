import os
import sys
import time
import pandas as pd
from datetime import datetime, date, timedelta
from pathlib import Path
from dotenv import load_dotenv
from prophet import Prophet
import snowflake.connector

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

MIN_DAYS = 14


def get_connection():
    return snowflake.connector.connect(**SNOWFLAKE_CONN)


def fetch_all_revenue():
    """Fetch all historical daily revenue."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            DATE(ORDER_DATE) AS ds,
            SUM(REVENUE)     AS y
        FROM ECOMMERCE.MART.FACT_ORDERS
        GROUP BY DATE(ORDER_DATE)
        ORDER BY ds
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    df = pd.DataFrame(rows, columns=["ds", "y"])
    df["ds"] = pd.to_datetime(df["ds"])
    print(f"Fetched {len(df)} days of revenue data")
    return df


def run_forecast_for_date(df_all, run_date):
    """Run Prophet using only data available up to run_date, forecast 30 days ahead."""
    cutoff = pd.Timestamp(run_date)
    df = df_all[df_all["ds"] <= cutoff].copy()

    if len(df) < MIN_DAYS:
        print(f"[{run_date}] Only {len(df)} days of data — skipping")
        return None

    model = Prophet(
        yearly_seasonality=False,
        weekly_seasonality=True,
        daily_seasonality=False,
    )
    model.fit(df)

    future = model.make_future_dataframe(periods=30)
    forecast = model.predict(future)

    # Keep only future rows beyond the cutoff
    forecast = forecast[forecast["ds"] > cutoff]
    result = forecast[["ds", "yhat", "yhat_lower", "yhat_upper"]].copy()

    result["yhat"]       = result["yhat"].clip(lower=0).round(2)
    result["yhat_lower"] = result["yhat_lower"].clip(lower=0).round(2)
    result["yhat_upper"] = result["yhat_upper"].clip(lower=0).round(2)

    return result


def save_forecast(forecast, run_date):
    """Insert forecast rows with the given run_date."""
    conn = get_connection()
    cursor = conn.cursor()

    # Delete any existing rows for this run_date to allow reruns
    cursor.execute("DELETE FROM ECOMMERCE.MART.FORECAST_REVENUE WHERE RUN_DATE = %s", (run_date,))

    for _, row in forecast.iterrows():
        cursor.execute("""
            INSERT INTO ECOMMERCE.MART.FORECAST_REVENUE (ds, yhat, yhat_lower, yhat_upper, run_date)
            VALUES (%s, %s, %s, %s, %s)
        """, (row["ds"].date(), row["yhat"], row["yhat_lower"], row["yhat_upper"], run_date))

    conn.commit()
    cursor.close()
    conn.close()


def run_backfill(start_date, end_date):
    """Run forecast backfill for each date in range."""
    print(f"Starting forecast backfill from {start_date} to {end_date}...")
    df_all = fetch_all_revenue()

    current = start_date
    total_days = (end_date - start_date).days + 1
    day_num = 0

    while current <= end_date:
        day_num += 1
        t_start = time.time()

        forecast = run_forecast_for_date(df_all, current)

        if forecast is not None:
            save_forecast(forecast, current)
            elapsed = time.time() - t_start
            print(f"Day {day_num}/{total_days} — {current} — {len(forecast)} rows saved ({elapsed:.1f}s)")
        
        current += timedelta(days=1)

    print("Forecast backfill complete.")


if __name__ == "__main__":
    # Backfill from March 15 (first date with 14+ days of history) to yesterday
    start = date(2026, 3, 15)
    end   = date.today() - timedelta(days=1)
    run_backfill(start, end)