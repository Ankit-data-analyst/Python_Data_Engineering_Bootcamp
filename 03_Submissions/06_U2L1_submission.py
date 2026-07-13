import csv

def validate_header(reader):
    expected_columns = {"inventory_id","snapshot_date","dealer_id","product_id","on_hand_qty","on_order_qty","reorder_point","reorder_qty"
                        ,"last_restock_date","last_sale_date"}
    if(set(reader.fieldnames)!=expected_columns):
        raise ValueError('Header Mismatch')
    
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
    valid, errors = validate_row(cleaned)

    if valid:
        return cleaned
    else:
        print("Validation Errors:", errors)
        return None
    
def read_inventory(path):
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        validate_header(reader)
        for row in reader:
            yield row
count = 0

# Usage in pipeline
for inventory_row in read_inventory("../01_Data/dirty/inventory.csv"):
    # Each row processed individually
    count+=1
    inventory_row = validate_and_load(inventory_row)
    if(count<=5):
        print(inventory_row)

