#!/usr/bin/env python3
"""
Project Vigilant (L2 Warranty Copilot) Seeding Script
Seeds the 'Loose Battery Fastener Recall' intervention (INT-VIGILANT-101) in planning_bom.db
"""

import sqlite3
import os
import json
import time

DB_FILE = "planning_bom.db"

def seed_vigilant():
    print("=== SEEDING PROJECT VIGILANT L2 WARRANTY ANOMALY ===")
    if not os.path.exists(DB_FILE):
        print(f"Error: Database {DB_FILE} not found.")
        return False
        
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # 1. Update AGT-WAR-L2 description and status
    cursor.execute("""
        UPDATE planning_ai_agents 
        SET name = 'Vigilant L2 Warranty Copilot',
            description = 'Continuously cross-references active customer warranty claims with telemetry and MES fastening logs to isolate suspect manufacturing defects and calculate failure posterior probability.',
            last_status = 'ANALYZING'
        WHERE agent_id = 'AGT-WAR-L2';
    """)
    print("Updated agent metadata for AGT-WAR-L2.")
    
    # 2. Formulate high-fidelity Bayesian CoT reasoning chain
    cot_vigilant = [
        {
            "title": "Step 1: NLP Transcript Mining",
            "desc": "Parsed unstructured dealer mechanic workshop notes in aftersales_warranty.db. Isolated key tokens matching ('loose bolt', 'torque fault', 'micro-vibrations') across 3 independent work orders (WO-0001, WO-0003, WO-0004) for Batch 'BATT-OCT-25B' premium EVs."
        },
        {
            "title": "Step 2: Structured Correlation Aggregation",
            "desc": "Cross-referenced affected VINs with factory assembly records in manufacturing_mes.db. Discovered all 3 vehicles recorded out-of-spec torque values (average 35.58 Nm against design standard 45.0 Nm) at BOLT-STN-04 on LINE-B on Bolt Index #4."
        },
        {
            "title": "Step 3: Bayesian Quality Inference",
            "desc": "Formulated posterior probability P(B4 | H) = [P(H | B4) * P(B4)] / P(H). Grounded variables: Fleet size N = 10,000, under-torque defect rate P(B4) = 12%, road thermal warn incident rate P(H) = 1.5%, conditional road warning rate given defect P(H | B4) = 9.17%. Computed P(B4 | H) = 73.33% posterior probability of systemic fastening spindle calibration failure."
        },
        {
            "title": "Step 4: Financial Exposure & Risk Forecast",
            "desc": "Evaluated risk for 2,500 active vehicles in batch BATT-OCT-25B. At average replacement/repair cost of $12,500 per unit, total exposure is $2,862,500.00. Remediation recalibration tooling capex is $45,000.00, yielding projected net savings (ROI) of $2,817,500.00."
        }
    ]
    
    timestamp_now = time.strftime("%Y-%m-%d %H:%M:%S")
    intervention_id = "INT-VIGILANT-101"
    
    p_int = (
        intervention_id,
        "AGT-WAR-L2",
        timestamp_now,
        "Loose Battery Fastener Recall: High road thermal warning rate (9.17%) correlated with factory bolt torque defects (35.58 Nm average) on Bolt Index #4 at Station BOLT-STN-04 on LINE-B.",
        json.dumps(cot_vigilant),
        "[PENDING APPROVAL] Release Engineering Change Order (ECO) to add safety-critical thread-locking adhesive to PART-001 (+8.0% unit cost multiplier) and escalate Fastening deliverables to CRITICAL risk.",
        "PENDING_HUMAN_APPROVAL"
    )
    
    # Check if intervention exists
    cursor.execute("SELECT COUNT(*) FROM planning_agent_interventions WHERE intervention_id = ?;", (intervention_id,))
    exists = cursor.fetchone()[0]
    
    if exists:
        cursor.execute("""
            UPDATE planning_agent_interventions 
            SET timestamp = ?, context = ?, reasoning_chain = ?, action_taken = ?, status = ?
            WHERE intervention_id = ?;
        """, (p_int[2], p_int[3], p_int[4], p_int[5], p_int[6], intervention_id))
        print(f"Updated pending intervention {intervention_id}.")
    else:
        cursor.execute("""
            INSERT INTO planning_agent_interventions (intervention_id, agent_id, timestamp, context, reasoning_chain, action_taken, status)
            VALUES (?, ?, ?, ?, ?, ?, ?);
        """, p_int)
        print(f"Seeded pending intervention {intervention_id}.")
        
    conn.commit()
    conn.close()
    print("=== SEEDING COMPLETED SUCCESSFULLY ===\n")
    return True

if __name__ == "__main__":
    seed_vigilant()
