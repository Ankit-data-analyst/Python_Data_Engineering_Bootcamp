import json

#Narrow handling of DATA ERRORS
class DataValidationError(Exception):
    pass

def validate_record(record):
    if not record.get("product_id"):
        raise DataValidationError("Missing product_id")


#main file
PATH = "../01_Data/dirty/sales_logs.jsonl"

processed = 0
malformed_json = 0
validation_failed = 0
line_number = 0

with open(PATH, newline="") as f:
    for line in f:

        line_number+=1
        
        try:
            record = json.loads(line)

        except json.JSONDecodeError as e:
            malformed_json += 1
            print(f"[JSON ERROR] Line {line_number}: {e}")
            continue

        try:
            validate_record(record)

        except DataValidationError as e:
            validation_failed += 1
            print(f"[VALIDATION ERROR] Line {line_number}: {e}")
            continue

        processed += 1

print()
print("========== SUMMARY ==========")
print(f"Processed Records   : {processed}")
print(f"Malformed JSON      : {malformed_json}")
print(f"Validation Failures : {validation_failed}")