from dotenv import load_dotenv
from pathlib import Path
from datetime import datetime, timedelta
from data_generator import generate_orders
from ingestion import get_connection, load_orders

load_dotenv(dotenv_path=Path(__file__).parent.parent / ".env")

def run_backfill(days=30):
    print(f"Starting backfill for {days} days...")
    conn = get_connection()
    cursor = conn.cursor()

    for i in range(days, 0, -1):
        date = datetime.utcnow() - timedelta(days=i)
        orders = generate_orders(date=date)
        load_orders(cursor, orders)
        print(f"Day {days - i + 1}/{days} — {date.strftime('%Y-%m-%d')} — {len(orders)} orders loaded")

    conn.commit()
    cursor.close()
    conn.close()
    print("Backfill complete.")

if __name__ == "__main__":
    run_backfill(days=33)