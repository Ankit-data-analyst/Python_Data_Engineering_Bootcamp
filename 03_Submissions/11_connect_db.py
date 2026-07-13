#Connecting to postgresql with the help of psycopg2
import psycopg2
import os
from dotenv import load_dotenv
import logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
load_dotenv()
conn = psycopg2.connect(
    host = os.getenv('host'),
    database = os.getenv('db_name'),
    user = os.getenv('user'),
    password = os.getenv('password'),
    port = 5432
)
#Connecting to postgresql and checking the established connection with the database
with psycopg2.connect(
    host = os.getenv('host'),
    database = os.getenv('db_name'),
    user = os.getenv('user'),
    password = os.getenv('password'),
    port = 5432
) as conn:
    with conn.cursor() as cursor:
        cursor.execute("SELECT 1;")
        result = cursor.fetchone()
        logging.info(result)