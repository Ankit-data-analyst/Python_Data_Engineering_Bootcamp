import csv
import logging
import time


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

def validate_header(reader):
    expected_columns = {"inventory_id","snapshot_date","dealer_id","product_id","on_hand_qty","on_order_qty","reorder_point",
        "reorder_qty","last_restock_date","last_sale_date"}

    if set(reader.fieldnames) != expected_columns:
        logging.error("Stage=INGEST | Error=Header Mismatch")
        raise ValueError("Header Mismatch")

def normalize_null(value):
    if value is None:
        return None

    value = value.strip()

    if value.upper() in {"", "NA", "NULL"}:
        return None

    return value


def safe_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def safe_float(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def clean_row(row):

    cleaned = row.copy()

    cleaned["inventory_id"] = normalize_null(cleaned.get("inventory_id"))
    cleaned["dealer_id"] = normalize_null(cleaned.get("dealer_id"))
    cleaned["product_id"] = normalize_null(cleaned.get("product_id"))

    cleaned["on_hand_qty"] = safe_int(cleaned.get("on_hand_qty"))
    cleaned["on_order_qty"] = safe_int(cleaned.get("on_order_qty"))
    cleaned["reorder_point"] = safe_int(cleaned.get("reorder_point"))
    cleaned["reorder_qty"] = safe_int(cleaned.get("reorder_qty"))

    return cleaned


def validate_row(row):

    errors = []

    if row["inventory_id"] is None:
        errors.append("E006")

    if row["dealer_id"] is None:
        errors.append("E001")

    if row["product_id"] is None:
        errors.append("E005")

    if row["on_hand_qty"] is None:
        errors.append("E007")

    if row["reorder_point"] is None:
        errors.append("E008")

    return len(errors) == 0, errors


def validate_and_load(row):

    cleaned = clean_row(row)

    inventory_id = cleaned.get("inventory_id")
    dealer_id = cleaned.get("dealer_id")
    product_id = cleaned.get("product_id")

    logging.info(f"Stage=VALIDATE | inventory_id={inventory_id} | dealer_id={dealer_id} | product_id={product_id}")

    valid, errors = validate_row(cleaned)

    if valid:

        logging.info(f"Stage=LOAD | inventory_id={inventory_id} | dealer_id={dealer_id} | product_id={product_id} | Action=Loaded")
        return cleaned

    else:

        logging.error(f"Stage=LOAD | inventory_id={inventory_id} | dealer_id={dealer_id} | product_id={product_id} | Errors={','.join(errors)} | Action=Rejected")
        return None



def read_inventory(path):

    with open(path, newline="") as f:

        reader = csv.DictReader(f)
        validate_header(reader)

        for row in reader:
            yield row

PATH = "../01_Data/dirty/inventory.csv"

logging.info(f"Stage=INGEST | File={PATH}")

start = time.time()

processed = 0
failed = 0

count = 0

for inventory_row in read_inventory(PATH):

    cleaned = validate_and_load(inventory_row)

    if cleaned is not None:
        processed += 1
        if count < 5:
            print(cleaned)
    else:
        failed += 1
    count += 1

duration = round(time.time() - start, 2)

logging.info(f"Stage=COMPLETE | Total_rows={count} | Processed={processed} | Failed_rows={failed} | Duration_sec={duration}")