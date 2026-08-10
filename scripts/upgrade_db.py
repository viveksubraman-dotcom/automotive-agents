#!/usr/bin/env python3
"""
Database Upgrade & L2/L3 Agent Seeding Script
Upgrades planning_bom.db schema and registers:
- AGT-PLAN-01 (Aether L3 Quality Loop Agent)
- AGT-SUPP-L2 (Sentinel L2 Sourcing Optimizer)
- AGT-FIN-L2 (Sentinel L2 Credit Underwriter)
- AGT-WAR-L2 (Sentinel L2 Fraud Claims Auditor)
Seeds pending L2 recommendations for human authorization.
"""

import sqlite3
import os
import json
import time

DB_FILE = "planning_bom.db"

def upgrade_schema_and_seed():
    print("=== STARTING AUTOMETRIC DATABASE SCHEMA UPGRADE ===")
    if not os.path.exists(DB_FILE):
        print(f"Error: Database {DB_FILE} not found. Run generate_automotive_data.py first.")
        return False
        
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # 1. Upgrade schema of planning_agent_interventions (add status column if missing)
    try:
        cursor.execute("PRAGMA table_info(planning_agent_interventions);")
        columns = [col[1] for col in cursor.fetchall()]
        if "status" not in columns:
            print("Upgrading schema: Adding 'status' column to 'planning_agent_interventions'...")
            cursor.execute("ALTER TABLE planning_agent_interventions ADD COLUMN status TEXT DEFAULT 'RELEASED_AUTONOMOUS';")
            print("Schema upgraded successfully!")
        else:
            print("'status' column already exists in 'planning_agent_interventions'. Skipping migration.")
    except Exception as e:
        print(f"Failed to alter table: {e}")
        conn.close()
        return False

    # 2. Register / update the L3 and L2 Agents in planning_ai_agents
    new_agents = [
        (
            "AGT-PLAN-01",
            "Aether L3 Quality Loop Agent",
            "Validation",
            "L3",
            "Autonomous closed-loop feedback agent tracing telematics anomalies back to station bolt indices, calculating Bayesian probabilities, and executing ECO writebacks.",
            "IDLE"
        ),
        (
            "AGT-SUPP-L2",
            "Sentinel L2 Sourcing Optimizer",
            "Engineering",
            "L2",
            "Senses supply chain risk signals and compiles alternative logistics routes and contract volume re-allocations for procurement sign-off.",
            "IDLE"
        ),
        (
            "AGT-FIN-L2",
            "Sentinel L2 Credit Underwriter",
            "Production & Controls",
            "L2",
            "Senses delinquency alerts in sales finance portfolios and generates payment restructuring plans to protect customer solvency.",
            "IDLE"
        ),
        (
            "AGT-WAR-L2",
            "Sentinel L2 Fraud Claims Auditor",
            "Validation",
            "L2",
            "Cross-references active customer warranty claims with telemetry and MES fastening logs to flag suspect claims for auditor disputation.",
            "IDLE"
        )
    ]
    
    try:
        for agent in new_agents:
            agent_id, name, phase, maturity, desc, last_status = agent
            # Check if agent exists
            cursor.execute("SELECT COUNT(*) FROM planning_ai_agents WHERE agent_id = ?;", (agent_id,))
            exists = cursor.fetchone()[0]
            if exists:
                cursor.execute("""
                    UPDATE planning_ai_agents 
                    SET name = ?, phase = ?, maturity_level = ?, description = ?
                    WHERE agent_id = ?;
                """, (name, phase, maturity, desc, agent_id))
                print(f"Updated agent metadata for {agent_id}.")
            else:
                cursor.execute("""
                    INSERT INTO planning_ai_agents (agent_id, name, phase, maturity_level, description, last_status)
                    VALUES (?, ?, ?, ?, ?, ?);
                """, agent)
                print(f"Registered new agent {agent_id}.")
    except Exception as e:
        print(f"Failed to register agents: {e}")
        conn.close()
        return False

    # 3. Seed pending L2 recommendations
    timestamp_now = time.strftime("%Y-%m-%d %H:%M:%S")
    
    cot_sourcing = [
        {"title": "Step 1: Ingesting Risk Signals", "desc": "Strategic Supplier 'Volt Storage Corp' (SUPP-VOLT) registered a financial risk rating spike from 0.15 to 0.45 inside supply_chain.db."},
        {"title": "Step 2: Program Impact Analysis", "desc": "Located 1 active vehicle program ('AETHER-EV') using PART-001 battery cores from SUPP-VOLT, representing $4.2M in downstream milestone revenue exposure."},
        {"title": "Step 3: Alternative Discovery", "desc": "Scanned alternative global supplier directory. Identified German manufacturer 'Ionic Technologies GmbH' (SUPP-IONIC) as qualified compatibility supplier of PART-001 cores."},
        {"title": "Step 4: Solvency & ESG Audit", "desc": "Parsed unstructured audit brief 'gs://automotive-datalake/supplier_esg_ionic.txt' in GCS. Extracted solvency risk of 0.12 (Very Low) and Scope 1 carbon emission rating of 1.2 t CO2e."},
        {"title": "Step 5: Formulating Proposal", "desc": "Proposed contract migration shifting 35% of PART-001 volume to SUPP-IONIC. This hedges production downtime risk. Adjusted part unit cost increases from $6,500.00 to $7,020.00 (+8.0% thread-locking adhesive compound addition)."}
    ]
    
    cot_finance = [
        {"title": "Step 1: Ingesting Portfolio Payment History", "desc": "Scanned finance_payments and isolated active accounts with delinquency status = 'OVERDUE'."},
        {"title": "Step 2: Credit Solvency Sensing", "desc": "Groups borrowers by FICO score inside sales_finance.db. Detected overdue delinquency rate of 12.75% across the subprime (<660 FICO) credit segment."},
        {"title": "Step 3: Mitigation Simulation", "desc": "Simulated restructured APR profiles. Modeled an interest rate reduction (from standard 11.5% down to 7.9% APR) and 4-month amortization extension for 15 overdue subprime accounts."},
        {"title": "Step 4: Net Capital Exposure Benefit", "desc": "Restructuring prevents active vehicle repossessions, eliminating shipping, auction depreciation, and bad-debt write-off capex, yielding an estimated net savings (ROI) of $142,500.00."}
    ]

    pending_interventions = [
        (
            "INT-SENTINEL-101",
            "AGT-SUPP-L2",
            timestamp_now,
            "Supplier risk spike detected for PART-001 battery pack cores from Volt Storage Corp (SUPP-VOLT).",
            json.dumps(cot_sourcing),
            "[PENDING APPROVAL] Migrate 35% contract sourcing volume of PART-001 from Volt Storage Corp (SUPP-VOLT) to Ionic Technologies GmbH (SUPP-IONIC) to hedge logistics delay risk.",
            "PENDING_HUMAN_APPROVAL"
        ),
        (
            "INT-SENTINEL-102",
            "AGT-FIN-L2",
            timestamp_now,
            "Subprime borrower default risk has exceeded the 10% safety threshold (currently 12.75% overdue).",
            json.dumps(cot_finance),
            "[PENDING APPROVAL] Execute interest rate reduction (11.5% to 7.9% APR) and amortize payment profiles for 15 overdue subprime loan contracts to avoid repossession write-offs.",
            "PENDING_HUMAN_APPROVAL"
        )
    ]
    
    try:
        for p_int in pending_interventions:
            int_id, agent_id, ts, ctx, r_chain, action, status = p_int
            # Check if intervention already exists
            cursor.execute("SELECT COUNT(*) FROM planning_agent_interventions WHERE intervention_id = ?;", (int_id,))
            exists = cursor.fetchone()[0]
            if exists:
                # Update it
                cursor.execute("""
                    UPDATE planning_agent_interventions 
                    SET timestamp = ?, context = ?, reasoning_chain = ?, action_taken = ?, status = ?
                    WHERE intervention_id = ?;
                """, (ts, ctx, r_chain, action, status, int_id))
                print(f"Updated pending recommendation {int_id}.")
            else:
                cursor.execute("""
                    INSERT INTO planning_agent_interventions (intervention_id, agent_id, timestamp, context, reasoning_chain, action_taken, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?);
                """, p_int)
                print(f"Seeded pending recommendation {int_id}.")
                
            # Update agent status to ANALYZING to indicate pending recommendation
            cursor.execute("""
                UPDATE planning_ai_agents 
                SET last_status = 'ANALYZING' 
                WHERE agent_id = ?;
            """, (agent_id,))
            
        conn.commit()
        print("Database seeding completed successfully!")
    except Exception as e:
        print(f"Database write error during seeding: {e}")
        conn.rollback()
        conn.close()
        return False
        
    conn.close()
    print("=== AUTOMETRIC DATABASE UPGRADE COMPLETE ===\n")
    return True

if __name__ == "__main__":
    upgrade_schema_and_seed()
