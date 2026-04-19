import os
import snowflake.connector
from dotenv import load_dotenv
from pathlib import Path
from data_generator import generate_orders, PRODUCTS, USERS

load_dotenv(dotenv_path=Path(__file__).parent.parent / ".env")

def get_connection():
    try:
        conn = snowflake.connector.connect(
            account=os.getenv("SNOWFLAKE_ACCOUNT"),
            user=os.getenv("SNOWFLAKE_USER"),
            password=os.getenv("SNOWFLAKE_PASSWORD"),
            warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
            database=os.getenv("SNOWFLAKE_DATABASE"),
            schema=os.getenv("SNOWFLAKE_SCHEMA")
        )
        print("Snowflake connected successfully.")
        return conn
    except Exception as e:
        print(f"Snowflake connection failed: {e}")
        raise

def load_products(cursor, products):
    for product in products:
        cursor.execute("""
            MERGE INTO RAW_PRODUCTS AS target
            USING (SELECT %s AS PRODUCT_ID) AS source
            ON target.PRODUCT_ID = source.PRODUCT_ID
            WHEN NOT MATCHED THEN INSERT (
                PRODUCT_ID, TITLE, PRICE, CATEGORY, DESCRIPTION, IMAGE_URL
            ) VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            product["id"],
            product["id"],
            product["title"],
            product["price"],
            product["category"],
            product["description"],
            product["image"]
        ))
    print(f"Products loaded: {len(products)}")

def load_users(cursor, users):
    for user in users:
        cursor.execute("""
            MERGE INTO RAW_USERS AS target
            USING (SELECT %s AS USER_ID) AS source
            ON target.USER_ID = source.USER_ID
            WHEN NOT MATCHED THEN INSERT (
                USER_ID, EMAIL, USERNAME, FIRST_NAME, LAST_NAME, PHONE, CITY, STREET, ZIPCODE
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            user["id"],
            user["id"],
            user["email"],
            user["username"],
            user["name"]["firstname"],
            user["name"]["lastname"],
            user["phone"],
            user["address"]["city"],
            f"{user['address']['number']} {user['address']['street']}",
            user["address"]["zipcode"]
        ))
    print(f"Users loaded: {len(users)}")

def load_orders(cursor, orders):
    for order in orders:
        cursor.execute("""
            MERGE INTO RAW_ORDERS AS target
            USING (SELECT %s AS ORDER_ID) AS source
            ON target.ORDER_ID = source.ORDER_ID
            WHEN NOT MATCHED THEN INSERT (
                ORDER_ID, USER_ID, PRODUCT_ID, QUANTITY, UNIT_PRICE, DISCOUNT, STATUS, CREATED_AT
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            order["order_id"],
            order["order_id"],
            order["user_id"],
            order["product_id"],
            order["quantity"],
            order["unit_price"],
            order["discount"],
            order["status"],
            order["created_at"]
        ))
    print(f"Orders loaded: {len(orders)}")

if __name__ == "__main__":
    print("Starting ingestion...")
    conn = get_connection()
    cursor = conn.cursor()

    load_products(cursor, PRODUCTS)
    load_users(cursor, USERS)

    conn.commit()
    cursor.close()
    conn.close()
    print("Products and users loaded successfully.")