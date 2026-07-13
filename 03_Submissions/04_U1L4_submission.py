import csv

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
if __name__ == "__main__":
    main()