import csv
import json 
product_data = []
with open('../01_Data/dirty/product.csv') as f_open:
    rows = csv.DictReader(f_open)
    for row in rows:
        product_data.append(row)
    print(f"{len(product_data)} records found from products table")
#We can use sets to find if there are duplicates present in the set or not it requries least computation and memory
seen = set()
duplicates = []
for row in product_data:
    sku = row.get("sku")
    #If it is already present in the set then we need to append it to duplicates
    if sku in seen:
        duplicates.append(sku)
    #Else if it is not present in the set then we append it to the set 
    else:
        seen.add(sku)
print(f"Found {len(seen)} SKUs")
print(f"Found {len(duplicates)} duplicates in the product sku")
#We can use dictionaries to find out if the no of products in a category
category_count = {}
for row in product_data:
    category = row.get("category")
    #If its not present then initialise it otherwise iw would give key error 
    if category not in category_count:
        category_count[category] = 0
    #If its already there then increment the count by 1
    category_count[category]+=1
print(category_count)



#Reading json lines
sales_record = []
quantity_sold = {}
PATH = "../01_Data/dirty/sales_logs.jsonl"
with open(PATH,"r",newline="" ) as f:
    for line in f:
        try:
            sales_record.append(json.loads(line)) #Syntax to load a json line 
        except json.JSONDecodeError:
            continue
print(f"{len(sales_record)} records found from sales records")
#Get the product id and find the quanity of product sold for that product id in the json
for row in sales_record:
    if not row.get("product_id"):
        print(f"{row['event_id']} = None")
    else:
        product = row["product_id"]
        if product not in quantity_sold:
            quantity_sold[product] = 0
        quantity_sold[product]+=row["qty"]
print(quantity_sold)