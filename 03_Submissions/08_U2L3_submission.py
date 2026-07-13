import csv
import json
from datetime import datetime
def validate_inventory():
    dealer_data = []
    with open('../01_Data/dirty/dealer.csv') as f_open:
        rows = csv.DictReader(f_open)
        for row in rows:
            dealer_data.append(row)
    def load_dealer_ids():
        dealer_ids = []
        for row in dealer_data:
            dealer_ids.append(row.get('dealer_id'))
        return dealer_ids
    product_data = []
    with open('../01_Data/dirty/product.csv') as f_open:
        rows = csv.DictReader(f_open)
        for row in rows:
            product_data.append(row)
    print(len(product_data))
    def load_product_ids():
        product_ids = []
        for row in product_data:
            product_ids.append(row.get('product_id'))
        return product_ids
    inventory_data = []
    #Open using context manager
    with open('../01_Data/dirty/inventory.csv') as f_open:
    
        rows = csv.DictReader(f_open)
        #Append the data into a list
        for row in rows:
            inventory_data.append(row)
    print(len(inventory_data))
    #Required Field Check for inventory
    def check_required(row):
        errors = []
        required = ["inventory_id", "dealer_id", "product_id", "on_hand_qty"]
        
        for field in required:
            if not row.get(field):
                errors.append(f"Missing {field}")
        
        return errors
    #Type validation check for numbers in inventory
    def check_type(row):
        errors = []
        
        try:
            int(row.get("on_hand_qty"))
            int(row.get("on_order_qty"))
            int(row.get("reorder_point"))
            int(row.get("reorder_qty"))
        except (TypeError, ValueError):
            errors.append("Invalid quantity type")
        
        return errors
    #Type validation check for dates in inventory
    def check_date(row):
        errors = []
        try:
            snapshot_date = row.get("snapshot_date")
            if snapshot_date:
                datetime.strptime(snapshot_date, "%d-%m-%Y")
            last_restock_date = row.get("last_restock_gate")
            if last_restock_date:
                datetime.strptime(last_restock_date, "%d-%m-%Y")
            last_sale_date = row.get("last_sale_date")
            if last_sale_date:
                datetime.strptime(last_sale_date, "%d-%m-%Y")
        except (TypeError, ValueError):
            errors.append("Invalid date format")
        
        return errors
    def check_range(row):
        errors = []
        
        try:
            qty = int(row.get("on_hand_qty", 0))
            if qty < 0:
                errors.append("Quantity cannot be negative")
            if qty > 10000:
                errors.append("Quantity exceeds maximum")
        except (TypeError, ValueError):
            pass
        
        return errors
    dealer_ids = set(load_dealer_ids())
    product_ids = set(load_product_ids())
    def check_fk(row):
        errors = []
        
        dealer = row.get("dealer_id")
        if dealer not in dealer_ids:
            errors.append("Invalid dealer_id")
        
        product = row.get("product_id")
        if product not in product_ids:
            errors.append("Invalid product_id")
        
        return errors


    with open("../01_Data/dirty/inventory.csv", newline="") as f_read, open("../04_Results/clean_inventory.csv", "w", newline="") as f_clean, open("../04_Results/reject_inventory.csv", "w", newline="") as f_reject:

        reader = csv.DictReader(f_read)

        clean_writer = csv.DictWriter(f_clean,fieldnames=reader.fieldnames)
        clean_writer.writeheader()

        reject_writer = csv.DictWriter(f_reject,fieldnames=reader.fieldnames + ["Errors"])
        reject_writer.writeheader()

        clean_count = 0
        reject_count = 0

        summary = {}

        for row in reader:

            errors = []

            errors.extend(check_required(row))
            errors.extend(check_type(row))
            errors.extend(check_date(row))
            errors.extend(check_range(row))
            errors.extend(check_fk(row))

            if len(errors) == 0:

                clean_writer.writerow(row)
                clean_count += 1

            else:

                row["Errors"] = ", ".join(errors)

                reject_writer.writerow(row)
                reject_count += 1

                for error in errors:
                    summary[error] = summary.get(error, 0) + 1
        summary['Total records'] = clean_count+reject_count
        summary['Clean records'] = clean_count
        summary['Reject reocrds'] = reject_count
    with open("../04_Results/validation_summary.json", "w") as f:

        json.dump(summary, f, indent=4)

    print(f"Clean Records    : {clean_count}")
    print(f"Rejected Records : {reject_count}")
    print(summary)
if __name__ == "__main__":
    validate_inventory()
    