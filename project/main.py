from ingest import download_from_s3
from ingest import validate_rows
from load import insert_rows
import psycopg2
import os
from dotenv import load_dotenv
load_dotenv()
conn = psycopg2.connect(
    host=os.getenv("host"),
    database=os.getenv("db_name"),
    user=os.getenv("user"),
    password=os.getenv("password"),
    port=5432
)

def main():
    df = download_from_s3('ankit-python-bootcamp','dealer.csv')
    valid,invalid = validate_rows(df)

    conn = psycopg2.connect(database='auto_parts')
    insert_rows(valid.values.tolist().conn)
    conn.close()

if __name__=='__main__':
    main()