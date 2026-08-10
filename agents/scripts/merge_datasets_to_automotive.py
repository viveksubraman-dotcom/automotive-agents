import subprocess
import json

PROJECT_ID = "genial-union-475913-i7"
DEST_DATASET = "automotive_dataset"
SRC_DATASETS = ["sentinel_operational", "sentinel_gold_layer"]

print(f"Starting migration of all tables to unified dataset '{DEST_DATASET}'...")

for src_dataset in SRC_DATASETS:
    print(f"\nScanning tables in source dataset: '{src_dataset}'...")
    
    # List tables in json format for reliable parsing
    cmd_list = [
        "bq", "--project_id", PROJECT_ID, "ls", 
        "--max_results", "100", "--format", "json", src_dataset
    ]
    result_list = subprocess.run(cmd_list, capture_output=True, text=True)
    
    stdout = result_list.stdout
    start_idx = stdout.find('[')
    if start_idx != -1:
        stdout = stdout[start_idx:]
    
    try:
        tables_info = json.loads(stdout)
    except json.JSONDecodeError as e:
        print(f"Error decoding JSON for {src_dataset}: {e}")
        print(f"Cleaned stdout was:\n{stdout}")
        continue
    
    # Copy each table
    for table_entry in tables_info:
        # Some outputs have different schemas depending on version
        table_id = table_entry.get("tableId") or table_entry.get("id", "").split(":")[-1].split(".")[-1]
        if not table_id:
            continue
            
        src_table_ref = f"{src_dataset}.{table_id}"
        dest_table_ref = f"{DEST_DATASET}.{table_id}"
        
        print(f"  Copying '{src_table_ref}' -> '{dest_table_ref}'...")
        
        cmd_cp = [
            "bq", "--project_id", PROJECT_ID, "cp", 
            "--force", src_table_ref, dest_table_ref
        ]
        result_cp = subprocess.run(cmd_cp, capture_output=True, text=True)
        
        if result_cp.returncode == 0:
            print(f"    Successfully copied '{table_id}'.")
        else:
            print(f"    Error copying '{table_id}':\n{result_cp.stderr}")

print("\nUnified dataset 'automotive_dataset' population complete!")
