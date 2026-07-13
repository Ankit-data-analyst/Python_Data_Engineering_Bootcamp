import os
import csv
import psycopg2
from dotenv import load_dotenv
import logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

load_dotenv()

# Connect to PostgreSQL
conn = psycopg2.connect(
    host=os.getenv("host"),
    database=os.getenv("db_name"),
    user=os.getenv("user"),
    password=os.getenv("password"),
    port=5432
)

def insert_dealer(connection, dealer_id, dealer_name, dealer_city):
    """
    Inserts a single dealer record using a parameterized query.
    """
    cursor = connection.cursor()

    sql = """
        INSERT INTO dealer
        (dealer_id, dealer_name, city)
        VALUES (%s, %s, %s)
    """

    cursor.execute(sql, (dealer_id, dealer_name, dealer_city))
    cursor.close()


inserted_count = 0

try:
    with open("clean/dealer_clean.csv", "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            insert_dealer(
                conn,
                row["dealer_id"],
                row["dealer_name"],
                row["city"]
            )
            inserted_count += 1

    
    conn.commit()

    logging.info(f"Successfully inserted {inserted_count} records.")

except Exception as e:
    conn.rollback()
    print("Error:", e)

finally:
    conn.close()