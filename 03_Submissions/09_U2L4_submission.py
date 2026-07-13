import os
import boto3
import logging
from dotenv import load_dotenv
import csv
load_dotenv()



logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


s3 = boto3.client(
    "s3",
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    region_name=os.getenv("AWS_REGION")
)


def list_bucket_objects(bucket_name):
    """List all objects in the S3 bucket."""

    try:

        logger.info(f"Stage=LIST | Bucket={bucket_name}")
        response = s3.list_objects_v2(Bucket=bucket_name)

        if "Contents" not in response:

            logger.warning(f"Stage=LIST | Bucket={bucket_name} | No objects found")
            return []

        objects = []

        for obj in response["Contents"]:
            logger.info(f"Found: {obj['Key']}")
            objects.append(obj["Key"])

        return objects

    except Exception as e:

        logger.error(f"Stage=LIST | Error={e}")
        return []
    
def download_from_s3(bucket, s3_key, local_path):
    """Download a file from S3."""
    try:

        logger.info(f"Stage=DOWNLOAD | Bucket={bucket} | Key={s3_key}")
        s3.download_file(bucket,s3_key,local_path)
        logger.info(f"Stage=COMPLETE | Downloaded={local_path}")
        return True

    except Exception as e:

        logger.error(f"Stage=DOWNLOAD | Error={e}")
        return False
    
BUCKET_NAME = "python-bootcamp-ankit"

print("Objects in Bucket:\n")

objects = list_bucket_objects(BUCKET_NAME)

for obj in objects:
    print(obj)

print("Downloading dealer.csv...")

download_from_s3(
    BUCKET_NAME,
    "dirty/dealer.csv",
    "dealer_downloaded.csv"
)




BUCKET_NAME = "python-bootcamp-ankit"
LOCAL_FILE = "../04_Results/dealer_downloaded.csv"
S3_KEY = "processed/clean_dealer.csv"

s3 = boto3.client(
    "s3",
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    region_name=os.getenv("AWS_REGION")
)
def upload_to_s3(local_path, bucket, s3_key):
    """Upload a local file to an S3 bucket."""

    try:

        print(f"[INFO] Uploading {local_path} to s3://{bucket}/{s3_key}")

        s3.upload_file(
            local_path,
            bucket,
            s3_key
        )

        print("[INFO] Upload Successful")

        return True

    except Exception as e:

        print(f"[ERROR] Upload Failed: {e}")

        return False

#Load the csv
def load_csv(filepath):
    with open(filepath, newline="") as f:
        reader = csv.DictReader(f)
        return list(reader), reader.fieldnames

#Strip the whitspace
def strip_whitespace(str):
    return str.strip()

#Normalize null values for strings
def normalize_null(str):
    #if string is none
    if str is None:
        return None
    #Trims the addtional spaces in the string
    str = str.strip()
    #Check if it is null empty or NA 
    if(str.upper()) in {"NA","","NULL"}:
        return None
    return str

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
    
#Clean row function to clean the data     
def clean_row(row):
    
    cleaned = row.copy()

    cleaned["dealer_name"] = normalize_null(cleaned.get("dealer_name"))
    cleaned["dealer_code"] = normalize_null(cleaned.get("dealer_code"))
    
    cleaned["city"] = strip_whitespace(cleaned.get("city", ""))
    cleaned["state"] = strip_whitespace(cleaned.get("state", ""))
    cleaned["region"] = strip_whitespace(cleaned.get("region", ""))
    cleaned["dealer_type"] = strip_whitespace(cleaned.get("dealer_type", ""))
    cleaned["email"] = strip_whitespace(cleaned.get("email", ""))

    cleaned["dealer_id"] = safe_int(cleaned.get("dealer_id"))
    cleaned["credit_terms_days"] = safe_int(cleaned.get("credit_terms_days"))

    return cleaned

#Validation Function with error logging
def validate(row):
    errors = []

    if row["dealer_id"] is None:
        errors.append("E001")

    if row["dealer_name"] is None:
        errors.append("E002")

    if row["region"] and row["region"].upper() not in {"NORTH","SOUTH","EAST","WEST"}:
        errors.append("E003")

    if row["credit_terms_days"] is None:
        errors.append("E004")

    return len(errors) == 0, errors

def main():

    rows, fieldnames = load_csv("../01_Data/dirty/dealer.csv")

    with open("../04_Results/clean_dealer.csv","w",newline="") as clean_file, open("../04_Results/reject_dealer.csv","w",newline="") as reject_file:

        clean_writer = csv.DictWriter(clean_file,fieldnames=fieldnames)
        clean_writer.writeheader()
        reject_writer = csv.DictWriter(reject_file,fieldnames=fieldnames + ["Errors"])
        reject_writer.writeheader()

        clean_count = 0
        reject_count = 0
        print(f"[INFO] Processing data")
        for row in rows:

            cleaned = clean_row(row)
            valid, errors = validate(cleaned)
            print(f"[INFO] Processing file")
            if valid:
                clean_writer.writerow(cleaned)
                clean_count += 1
            else:
                cleaned["Errors"] = ", ".join(errors)
                reject_writer.writerow(cleaned)
                reject_count += 1

        print(f"Clean Records : {clean_count}")
        print(f"Rejected Records : {reject_count}")
        upload_to_s3(LOCAL_FILE,BUCKET_NAME,S3_KEY)
if __name__ == "__main__":
    main()