import csv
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
#Strip the whitspace
def strip_whitespace(str):
    return str.strip()
#Log the errors
def validate_rows(row,errors):
    
    region = row.get('region')
    credit_terms_days = row.get('credit_terms_days')

    if(region and region.upper() not in ['NORTH','SOUTH','EAST','WEST']):
        errors.append('E003')
    if(credit_terms_days and str(credit_terms_days).isdigit()==False):
        errors.append('E004')

    if(len(errors)==0):
        return True,errors
    else:
        return False,errors

with open('/home/data02/Downloads/Python/01_Data/dirty/dealer.csv',newline='') as f_read, open('/home/data02/Downloads/Python/04_Results/clean_dealer.csv',mode='w',newline='') as f_write_clean, open('/home/data02/Downloads/Python/04_Results/reject_dealer.csv',mode='w',newline='') as f_write_reject:
    reader = csv.DictReader(f_read)
    clean = csv.DictWriter(f_write_clean,fieldnames=reader.fieldnames)
    clean.writeheader()
    reject = csv.DictWriter(f_write_reject,fieldnames = reader.fieldnames+['Errors'])
    reject.writeheader()

    clean_record,reject_record = 0,0

    for row in reader:

        valid = True
        errors = []

        print(f"[INFO]: Processing raw data from the file for {row.get('dealer_id')}")

        dealer_id = row.get('dealer_id')
        dealer_code = row.get('dealer_code')
        dealer_name = row.get('dealer_name')
        city = row.get('city')
        state = row.get('state')
        region = row.get('region')
        dealer_type = row.get('dealer_type')
        created_date = row.get('created_date')
        activity = row.get('is_active')
        email = row.get('email')
        phone = row.get('phone')
        credit_terms_days = row.get('credit_terms_days')

        dealer_name = normalize_null(dealer_name)
        dealer_code = normalize_null(dealer_code)

        city = strip_whitespace(city)
        state = strip_whitespace(state)
        region = strip_whitespace(region)
        dealer_type = strip_whitespace(dealer_type)
        email = strip_whitespace(email)

        dealer_id = safe_int(dealer_id)
        credit_terms_days = safe_int(credit_terms_days)

        if dealer_id is None:
            print(f"[ERROR] Dealer {dealer_id} is missing or not integer")
            errors.append('E001')
            valid = False
        if dealer_name is None:
            print(f"[ERROR] Dealer ({dealer_name}) is missing")
            errors.append('E002')
            valid = False
        if credit_terms_days is None:
            print(f"[ERROR] Invalid value for {credit_terms_days} ")
            valid = False

        

        row['dealer_id'] = dealer_id
        row['dealer_code'] = dealer_code
        row['dealer_name'] = dealer_name
        row['city'] = city
        row['state'] = state
        row['region'] = region
        row['dealer_type'] = dealer_type
        row['email'] = email
        row['credit_terms_days'] = credit_terms_days

        valid, errors = validate_rows(row,errors)

        if valid:
            clean.writerow(row)
            clean_record+=1
        else:
            row['Errors'] = (", ").join(errors)
            reject.writerow(row)
            reject_record+=1
    print(f'[INFO] Processed all files and found {clean_record} clean records and {reject_record} rejected records')
    