import os
import sqlite3
import csv
import subprocess

PROJECT_ID = "genial-union-475913-i7"
LOCATION = "us-central1"
DATASET_NAME = "automotive_dataset"

# 1. Create automotive_dataset in BigQuery
print(f"Creating BigQuery dataset '{DATASET_NAME}' in region '{LOCATION}'...")
subprocess.run([
    "bq", "--project_id", PROJECT_ID, "mk", "--dataset", 
    "--location", LOCATION, DATASET_NAME
])

# Find all SQLite files in the current workspace
db_files = [f for f in os.listdir(".") if f.endswith(".db")]
print(f"Found {len(db_files)} SQLite databases: {db_files}")

temp_csv = "temp_bq_upload.csv"

for db_file in db_files:
    print(f"\nProcessing database: {db_file}")
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()
    
    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
    tables = [row[0] for row in cursor.fetchall()]
    print(f"Tables found in {db_file}: {tables}")
    
    for table in tables:
        print(f"  Dumping table '{table}' to CSV...")
        cursor.execute(f"SELECT * FROM {table}")
        columns = [description[0] for description in cursor.description]
        rows = cursor.fetchall()
        
        # Write to temporary CSV
        with open(temp_csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(columns)
            writer.writerows(rows)
            
        print(f"  Uploading '{table}' to BigQuery dataset '{DATASET_NAME}'...")
        # Use bq load to upload table to BQ
        table_ref = f"{DATASET_NAME}.{table}"
        
        # Determine schema options if needed, but --autodetect is extremely robust
        load_cmd = [
            "bq", "--project_id", PROJECT_ID, "load",
            "--autodetect",
            "--source_format=CSV",
            "--skip_leading_rows=1",
            "--replace", # Replace any existing table
            table_ref,
            temp_csv
        ]
        
        result = subprocess.run(load_cmd, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"  Successfully loaded table '{table}' into BigQuery.")
        else:
            print(f"  Error loading table '{table}':\n{result.stderr}")
            
    conn.close()

if os.path.exists(temp_csv):
    os.remove(temp_csv)

print("\nAll database tables have been successfully processed!")
