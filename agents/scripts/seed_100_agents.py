#!/usr/bin/env python3
"""
Seed 100 Autonomous Agents into SQLite databases (planning_bom.db and aftersales_warranty.db)
"""

import os
import json
import sqlite3

def seed_database():
    registry_path = "agent_registry.json"
    if not os.path.exists(registry_path):
        print("Error: agent_registry.json not found!")
        return

    with open(registry_path, "r") as f:
        agents = json.load(f)

    db_paths = ["planning_bom.db", "aftersales_warranty.db"]

    for db_file in db_paths:
        if not os.path.exists(db_file):
            print(f"Skipping missing database: {db_file}")
            continue

        print(f"Seeding {db_file}...")
        conn = sqlite3.connect(db_file)
        cursor = conn.cursor()

        # Create planning_ai_agents table if not exists
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS planning_ai_agents (
                agent_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                pillar TEXT,
                sub_domain TEXT,
                phase TEXT,
                apqc_process_id TEXT,
                maturity_level TEXT NOT NULL,
                description TEXT NOT NULL,
                last_status TEXT DEFAULT 'IDLE'
            );
        """)

        # Add missing columns if table existed with old schema
        cursor.execute("PRAGMA table_info(planning_ai_agents);")
        existing_cols = [c[1] for c in cursor.fetchall()]

        for col, col_type in [("pillar", "TEXT"), ("sub_domain", "TEXT"), ("apqc_process_id", "TEXT")]:
            if col not in existing_cols:
                try:
                    cursor.execute(f"ALTER TABLE planning_ai_agents ADD COLUMN {col} {col_type};")
                    print(f"Added column {col} to planning_ai_agents in {db_file}")
                except Exception as e:
                    print(f"Column addition error for {col}: {e}")

        # Insert or Replace all 100 agents
        for agent in agents:
            cursor.execute("""
                INSERT OR REPLACE INTO planning_ai_agents 
                (agent_id, name, pillar, sub_domain, phase, apqc_process_id, maturity_level, description, last_status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
            """, (
                agent["agent_id"],
                agent["name"],
                agent["pillar"],
                agent["sub_domain"],
                agent["sub_domain"], # phase
                agent["apqc_process_id"],
                agent["maturity_level"],
                agent["description"],
                agent.get("last_status", "IDLE")
            ))

        conn.commit()

        cursor.execute("SELECT COUNT(*) FROM planning_ai_agents;")
        count = cursor.fetchone()[0]
        print(f"Database {db_file} now contains {count} agents.")
        conn.close()

if __name__ == "__main__":
    seed_database()
