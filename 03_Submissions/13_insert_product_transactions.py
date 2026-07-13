import csv
import logging
import os

import psycopg2
from dotenv import load_dotenv


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s : %(message)s"
)
def normalize_null(value):
    if value is None:
        return None

    value = value.strip()

    if value.upper() in ("", "NA", "NULL" ):
        return None

    return value

load_dotenv()
conn = psycopg2.connect(
    host=os.getenv("host"),
    database=os.getenv("db_name"),
    user=os.getenv("user"),
    password=os.getenv("password"),
    port=os.getenv("port", 5432)
)
#Check if the value is integer or not
def safe_int(value):
    try:
        return int(value)
    except (TypeError,ValueError):
        return None
#Check if the value is float or not
def safe_float(value):
    try:
        return float(value)
    except (TypeError,ValueError):
        return None

rows = []

with open("../01_Data/dirty/product.csv", "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)

    for row in reader:
        rows.append(row)


insert_sql = """
INSERT INTO products
(
    product_id,
    product_name,
    unit_price
)
VALUES
(
    %s,%s,%s
)
"""


try:

    with conn.cursor() as cursor:

        for row in rows:
            product_id = normalize_null(row['product_id'])
            product_name = normalize_null(row['product_name'])
            unit_price = normalize_null(row['unit_price'])
            unit_price = safe_float(unit_price)
            values = (
                
                int(product_id) if product_id is not None else None,
                product_name if product_name is not None else None,
                float(unit_price) if unit_price is not None else None
            )

            cursor.execute(insert_sql, values)

    conn.commit()

    logging.info(f"[SUCCESS] Committed {len(rows)} products")

except Exception as e:

    conn.rollback()

    logging.error("[ERROR] Transaction rolled back")
    logging.error(str(e))

finally:

    conn.close()