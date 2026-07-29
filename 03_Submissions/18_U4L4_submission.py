import hashlib
import logging

def generate_file_hash(file_path):
    hasher = hashlib.sha256()
    with open(file_path,"rb") as f:
        hasher.update(f.read())
    return hasher.hexdigest()

def already_processed(cursor,file_hash):
    cursor.execute(
        "SELECT 1 FROM load_tracking WHERE file_hash = %s",
        (file_hash,)
    )
    return cursor.fetchone() is not None

def record_processing(cursor,file_name,file_hash):
    cursor.execute(
        """INSERT INTO load_tracking
        (file_name,file_hash,processed_timestamp)
        VALUES (%s,%s,NOW())""",
        (file_name,file_hash)
    )

def main():
    file_path = "dirty/dealer.csv"

    #Generate hash
    file_hash = generate_file_hash(file_path)

    #Idemptotency gate
    if already_processed(cursor,file_hash):
        logger.info("File already processed")

        return
    