import os
import csv
import logging
import boto3
from dotenv import load_dotenv



load_dotenv()

BUCKET_NAME = "python-bootcamp-ankit"
S3_KEY = "dirty/dealer.csv"
LOCAL_FILE = "dealer_downloaded.csv"

CLEAN_FILE = "../04_Results/clean/dealer_clean.csv"
REJECT_FILE = "../04_Results/reject/dealer_reject.csv"



logging.basicConfig(
    filename="pipeline.log",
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



def download_from_s3(bucket, s3_key, local_path):
    """Download dealer.csv from S3."""

    try:

        logger.info(f"Stage=DOWNLOAD | File={s3_key}")

        s3.download_file(
            bucket,
            s3_key,
            local_path
        )

        logger.info("Download Successful")

        return True

    except Exception as e:

        logger.error(f"Download Failed: {e}")

        return False


def load_csv(filepath):

    with open(filepath, newline="") as f:

        reader = csv.DictReader(f)

        return list(reader), reader.fieldnames


def normalize_null(value):

    if value is None:
        return None

    value = value.strip()

    if value.upper() in {"", "NULL", "NA"}:
        return None

    return value


def strip_whitespace(value):

    return value.strip()


def safe_int(value):

    try:
        return int(value)

    except (TypeError, ValueError):
        return None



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
    cleaned["credit_terms_days"] = safe_int(
        cleaned.get("credit_terms_days")
    )

    return cleaned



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




def process_dealer():

    if not download_from_s3(
        BUCKET_NAME,
        S3_KEY,
        LOCAL_FILE
    ):
        return

    rows, fieldnames = load_csv(LOCAL_FILE)

    clean_count = 0
    reject_count = 0

    os.makedirs("clean", exist_ok=True)
    os.makedirs("reject", exist_ok=True)

    with open(CLEAN_FILE, "w", newline="") as clean_file, open(REJECT_FILE, "w", newline="") as reject_file:

        clean_writer = csv.DictWriter(clean_file,fieldnames=fieldnames)
        reject_writer = csv.DictWriter(reject_file,fieldnames=fieldnames + ["Errors"])

        clean_writer.writeheader()
        reject_writer.writeheader()

        for row in rows:

            cleaned = clean_row(row)
            valid, errors = validate(cleaned)

            if valid:

                clean_writer.writerow(cleaned)
                clean_count += 1

            else:

                cleaned["Errors"] = ", ".join(errors)
                reject_writer.writerow(cleaned)
                reject_count += 1

    logger.info(
        f"Stage=COMPLETE | "
        f"Clean={clean_count} | "
        f"Rejected={reject_count}"
    )
    print(f"Clean Records : {clean_count}")
    print(f"Rejected Records : {reject_count}")




def main():
    logger.info("Stage=PIPELINE_START")
    process_dealer()
    logger.info("Stage=PIPELINE_END")




if __name__ == "__main__":
    main()