import time
import csv
import logging
from functools import wraps
import boto3
import os

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s : %(message)s"
)
BUCKET_NAME = "python-bootcamp-ankit"
S3_KEY = "dirty/dealer.csv"
LOCAL_FILE = "dealer_downloaded.csv"

s3 = boto3.client(
    "s3",
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    region_name=os.getenv("AWS_REGION")
)

def retry(max_attempt = 3, initial_delay = 2):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):

            backoff = initial_delay

            for  attempt in range(max_attempt):
                try:
                    return func(*args, **kwargs)
                
                except Exception as e:
                    if attempt == max_attempt:
                        logging.error(f"Attepmt Failed for {attempt+1} times. No retries")
                        raise

                    logging.warnings(f"Retrying attempt number {attempt+1} failed.")
                    logging.info(f"Retrying in {backoff} seconds.")

                    time.sleep(backoff)
                    backoff = backoff * (2**attempt)
        return wrapper
    return decorator

@retry(max_attempt=3, initial_delay=2)
def download_from_s3(bucket, s3_key, local_path, response=True):
    logging.info("Downloading from S3---")
    s3.download_file(bucket,s3_key,local_path)
    if response:
        raise RuntimeError("Connection timed out while downloading.")
        
    return 'Successful'

logging.info("\n Test for Success")
try:
    logging.info(f"Download {download_from_s3(BUCKET_NAME,S3_KEY,response=False)}")
except Exception as e:
    logging.info(e)
    
logging.info("\n Test for Failure")
try:
    download_from_s3(BUCKET_NAME,S3_KEY,response=False)
except Exception as e:
    logging.info(f"Final Exception: {e}")