import os
import csv
import logging
import psycopg2
from dotenv import load_dotenv


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s : %(message)s"
)

logger = logging.getLogger(__name__)

BATCH_SIZE = 200

def normalize_null(value):
    if value is None:
        return None

    value = value.strip()

    if value.upper() in ("", "NA", "NULL"):
        return None

    return value


#Check if the value is int or not
def safe_int(value):
    try:
        return int(value)
    except (TypeError,ValueError):
        return None



load_dotenv()
conn = psycopg2.connect(
    host=os.getenv("host"),
    database=os.getenv("db_name"),
    user=os.getenv("user"),
    password=os.getenv("password"),
    port=os.getenv("port", 5432)
)

cursor = conn.cursor()
product_values = []

with open("../01_Data/dirty/product.csv", "r", encoding="utf-8") as file:

    reader = csv.DictReader(file)

    for row in reader:

        product_values.append(
            (
                safe_int(row["product_id"]),
                normalize_null(row["sku"]),
                normalize_null(row["category"])
            )
        )
insert_sql = """
INSERT INTO products
(
    product_id,
    sku,
    category
)
VALUES (%s,%s,%s)
"""


total_inserted = 0

for i in range(0, len(product_values), BATCH_SIZE):

    batch = product_values[i:i + BATCH_SIZE]

    try:

        cursor.executemany(insert_sql, batch)
        conn.commit()
        total_inserted += len(batch)
        logger.info(f"Batch {i // BATCH_SIZE + 1}: Inserted {len(batch)} rows")

    except Exception as e:

        conn.rollback()
        logger.error(f"Batch {i // BATCH_SIZE + 1} failed: {e}")

        break

logger.info(f"Total inserted: {total_inserted}")

cursor.close()
conn.close()