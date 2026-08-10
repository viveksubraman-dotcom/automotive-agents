#!/usr/bin/env python3
"""
Automotive Enterprise Federated Verification & Analytical Engine
Simulates a federated query engine (e.g. BigQuery Omni) by attaching 8 isolated 
operational databases in a single context, running cross-system audits, and exporting 
consolidated analytical datasets to a simulated BigQuery Lakehouse directory.
"""

import os
import sqlite3
import csv

LAKEHOUSE_DIR = "bigquery_lakehouse"

def ensure_lakehouse():
    if not os.path.exists(LAKEHOUSE_DIR):
        os.makedirs(LAKEHOUSE_DIR)
        print(f"Created BigQuery Lakehouse export directory at: {LAKEHOUSE_DIR}/")

def export_to_csv(filename, headers, rows):
    path = os.path.join(LAKEHOUSE_DIR, filename)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
    print(f"  [EXPORTED LAKEHOUSE TABLE] -> {path}")

def run_federated_verification():
    print("Initializing Federated Query Engine (Simulating BigQuery Omni)...")
    
    # We open a connection to planning_bom.db as our primary entry point,
    # then attach the other 7 databases to the connection dynamically!
    conn = sqlite3.connect("planning_bom.db")
    cursor = conn.cursor()
    
    # Databases to attach
    db_attachments = {
        "supply_chain.db": "sc",
        "manufacturing_mes.db": "mfg",
        "sales_dealership.db": "sales",
        "customer_cx.db": "cx",
        "connected_vehicle_iot.db": "iot",
        "aftersales_warranty.db": "service",
        "sales_finance.db": "fin"
    }
    
    for db_file, schema_alias in db_attachments.items():
        if not os.path.exists(db_file):
            raise FileNotFoundError(f"Missing required operational database: {db_file}. Please run generator first.")
        
        # SQLite ATTACH DATABASE command
        cursor.execute(f"ATTACH DATABASE '{db_file}' AS {schema_alias};")
        print(f"  [ATTACHED] {db_file} -> federated schema: '{schema_alias}'")

    print("\n" + "="*80)
    print("AUDIT QUERY 1: Supplier, Manufacturing Torque, & AI Claim Audit Join (APQC 11.0.3)")
    print("Tracing failed warranty claims back to low-torque anomalies, supplier batches, and AI audits...")
    print("="*80)
    
    # Updated query joining warranty claims, AI audits, vehicle assemblies, MES torque logs, and engineering parts catalog
    trace_query = """
    SELECT 
        w.claim_id,
        w.vin,
        v.line_id,
        v.battery_batch_id,
        t.station_id,
        t.actual_torque,
        p.part_number,
        p.supplier_code,
        w.approved_amount,
        a.rule_triggered,
        a.anomaly_probability,
        a.audit_decision
    FROM service.warranty_claims w
    JOIN service.warranty_claim_audits a ON w.claim_id = a.claim_id
    JOIN mfg.mfg_vehicles v ON w.vin = v.vin
    JOIN mfg.mfg_torque_logs t ON w.vin = t.vin AND t.status = 'FAIL'
    JOIN eng_bom_parts p ON w.defect_code = 'P0A7F' AND p.part_id = 'PART-001'
    WHERE a.audit_decision = 'AUDIT_REJECTED_RECALL_MAPPED';
    """
    
    cursor.execute(trace_query)
    results = cursor.fetchall()
    
    headers = [
        "Claim ID", "VIN", "Line ID", "Battery Batch", "Station ID", "Actual Torque", 
        "Part Number", "Supplier Code", "Approved Cost", "Rule Triggered", "Anomaly Prob", "Audit Decision"
    ]
    print(f"{headers[0]:<10} | {headers[1]:<18} | {headers[2]:<8} | {headers[3]:<16} | {headers[4]:<12} | {headers[5]:<13} | {headers[6]:<14} | {headers[7]:<10} | {headers[8]:<12}")
    print("-" * 140)
    for r in results[:5]: # Show top on console
        print(f"{r[0]:<10} | {r[1]:<18} | {r[2]:<8} | {r[3]:<16} | {r[4]:<12} | {r[5]:<13.2f} | {r[6]:<14} | {r[7]:<10} | ${r[8]:<11.2f}")
    
    export_headers = [h.lower().replace(" ", "_") for h in headers]
    export_to_csv("gold_manufacturing_warranty_trace.csv", export_headers, results)

    print("\n" + "="*80)
    print("AUDIT QUERY 2: Connected Telemetry & Thermal Decay Analytics (APQC 12.0.4)")
    print("Analyzing average and maximum battery temperatures for defective vs normal vehicles...")
    print("="*80)
    
    # Joins IoT Telemetry with MES manufacturing assembly line definitions
    thermal_query = """
    SELECT 
        v.line_id,
        v.battery_batch_id,
        COUNT(t.telemetry_id) as sample_count,
        ROUND(AVG(t.speed_kmh), 2) as avg_speed,
        ROUND(AVG(t.cell_temp), 2) as avg_temp,
        ROUND(MAX(t.cell_temp), 2) as max_temp
    FROM iot.connected_telemetry t
    JOIN mfg.mfg_vehicles v ON t.vin = v.vin
    GROUP BY v.line_id, v.battery_batch_id
    ORDER BY max_temp DESC;
    """
    
    cursor.execute(thermal_query)
    thermal_results = cursor.fetchall()
    t_headers = ["Line ID", "Battery Batch", "Logs Sampled", "Avg Speed km/h", "Avg Temp C", "Max Temp C"]
    print(f"{t_headers[0]:<10} | {t_headers[1]:<18} | {t_headers[2]:<12} | {t_headers[3]:<15} | {t_headers[4]:<10} | {t_headers[5]:<10}")
    print("-" * 88)
    for r in thermal_results:
        print(f"{r[0]:<10} | {r[1]:<18} | {r[2]:<12} | {r[3]:<15.2f} | {r[4]:<10.2f} | {r[5]:<10.2f}")
        
    export_t_headers = [h.lower().replace(" ", "_").replace("/", "_") for h in t_headers]
    export_to_csv("gold_connected_thermal_profiles.csv", export_t_headers, thermal_results)

    print("\n" + "="*80)
    print("AUDIT QUERY 3: Sales Finance Credit Score & Loan Default Correlation (APQC 9.0.3)")
    print("Analyzing payment delinquency rates against credit score brackets...")
    print("="*80)
    
    # Joins Sales Finance Loan Contracts & Payments with CX Customers Credit Scores
    risk_query = """
    SELECT 
        CASE 
            WHEN c.credit_score >= 750 THEN '1. Prime (750+)'
            WHEN c.credit_score >= 660 THEN '2. Near Prime (660-749)'
            ELSE '3. Subprime (<660)'
        END as credit_bracket,
        COUNT(DISTINCT p.payment_id) as total_payments_due,
        SUM(CASE WHEN p.status = 'OVERDUE' THEN 1 ELSE 0 END) as overdue_count,
        ROUND(CAST(SUM(CASE WHEN p.status = 'OVERDUE' THEN 1 ELSE 0 END) AS REAL) / COUNT(p.payment_id) * 100, 2) as default_rate_pct
    FROM fin.finance_payments p
    JOIN fin.finance_contracts f ON p.contract_id = f.contract_id
    JOIN cx.cx_customers c ON f.customer_id = c.customer_id
    GROUP BY credit_bracket
    ORDER BY credit_bracket ASC;
    """
    
    cursor.execute(risk_query)
    risk_results = cursor.fetchall()
    r_headers = ["Credit Bracket", "Payments Billed", "Overdue Payments", "Overdue %"]
    print(f"{r_headers[0]:<25} | {r_headers[1]:<15} | {r_headers[2]:<16} | {r_headers[3]:<10}")
    print("-" * 74)
    for r in risk_results:
        print(f"{r[0]:<25} | {r[1]:<15} | {r[2]:<16} | {r[3]:<10.2f}%")
        
    export_r_headers = [h.lower().replace(" ", "_").replace("%", "pct") for h in r_headers]
    export_to_csv("gold_finance_risk_correlation.csv", export_r_headers, risk_results)

    print("\n" + "="*80)
    print("AUDIT QUERY 4: Product Trim Revenue & Production Alignment (APQC 2.0.1)")
    print("Comparing vehicle model production volumes and finance origination revenue...")
    print("="*80)
    
    revenue_query = """
    SELECT 
        p.name as model_name,
        t.trim_name,
        COUNT(DISTINCT v.vin) as units_manufactured,
        COUNT(DISTINCT f.contract_id) as units_financed,
        ROUND(SUM(f.principal), 2) as total_capital_financed
    FROM planning_programs p
    JOIN planning_trims t ON p.program_id = t.program_id
    LEFT JOIN mfg.mfg_vehicles v ON t.trim_id = v.trim_id
    LEFT JOIN fin.finance_contracts f ON v.vin = f.vin
    GROUP BY model_name, t.trim_name
    ORDER BY total_capital_financed DESC;
    """
    
    cursor.execute(revenue_query)
    rev_results = cursor.fetchall()
    rev_headers = ["Model Code", "Trim Level", "Manufactured Units", "Financed Sales", "Total Financed Portfolio"]
    print(f"{rev_headers[0]:<15} | {rev_headers[1]:<15} | {rev_headers[2]:<18} | {rev_headers[3]:<14} | {rev_headers[4]:<24}")
    print("-" * 92)
    for r in rev_results:
         # Handle possible None values for total_capital_financed
         cap = r[4] if r[4] is not None else 0.0
         print(f"{r[0]:<15} | {r[1]:<15} | {r[2]:<18} | {r[3]:<14} | ${cap:<23.2f}")
        
    export_rev_headers = [h.lower().replace(" ", "_") for h in rev_headers]
    export_to_csv("gold_portfolio_revenue_alignment.csv", export_rev_headers, rev_results)

    print("\n" + "="*80)
    print("AUDIT QUERY 5: 18-Tollgate Program Management & Milestone Risk Auditing (APQC 2.0.1)")
    print("Observing the milestones, approvals, and deliverables risk profiles...")
    print("="*80)
    
    gate_query = """
    SELECT 
        p.name as program_name,
        COUNT(DISTINCT m.milestone_id) as total_milestones,
        SUM(CASE WHEN m.status = 'APPROVED' THEN 1 ELSE 0 END) as approved_milestones,
        SUM(CASE WHEN m.status = 'IN_REVIEW' THEN 1 ELSE 0 END) as in_review_milestones,
        SUM(CASE WHEN d.risk_level = 'HIGH' THEN 1 ELSE 0 END) as high_risk_deliverables
    FROM planning_programs p
    LEFT JOIN planning_program_milestones m ON p.program_id = m.program_id
    LEFT JOIN planning_tollgate_deliverables d ON m.milestone_id = d.milestone_id
    GROUP BY program_name
    ORDER BY total_milestones DESC;
    """
    
    cursor.execute(gate_query)
    gate_results = cursor.fetchall()
    gate_headers = ["Program Name", "Milestones Logged", "Approved Gates", "In-Review Gates", "High Risk Deliverables"]
    print(f"{gate_headers[0]:<20} | {gate_headers[1]:<18} | {gate_headers[2]:<14} | {gate_headers[3]:<15} | {gate_headers[4]:<22}")
    print("-" * 98)
    for r in gate_results:
         print(f"{r[0]:<20} | {r[1]:<18} | {r[2]:<14} | {r[3]:<15} | {r[4]:<22}")
        
    export_gate_headers = [h.lower().replace(" ", "_").replace("-", "_") for h in gate_headers]
    export_to_csv("gold_tollgate_milestone_audits.csv", export_gate_headers, gate_results)

    print("\n" + "="*80)
    print("AUDIT QUERY 6: OpenClaw Cold-Chain Logistics & AI Intervention Audit (APQC 11.0.4)")
    print("Tracing shipping temperature anomalies, supplier financial risk, and matching AI interventions...")
    print("="*80)
    
    # Joins supply_shipments with supply_suppliers and planning_agent_interventions
    # Filter for anomalous or backup shipments
    cold_chain_query = """
    SELECT 
        s.shipment_id,
        s.part_id,
        v.name as supplier_name,
        v.country as supplier_country,
        s.transit_temperature_c,
        s.customs_status,
        s.delay_hours,
        i.agent_id,
        i.timestamp as intervention_time,
        i.action_taken
    FROM sc.supply_shipments s
    JOIN sc.supply_suppliers v ON s.supplier_id = v.supplier_id
    LEFT JOIN planning_agent_interventions i ON i.agent_id = 'AGT-03' AND s.shipment_id IN ('SHIP-0045', 'SHIP-0046')
    WHERE s.transit_temperature_c > 20.0 OR s.shipment_id = 'SHIP-0046'
    ORDER BY s.shipment_id ASC;
    """
    
    cursor.execute(cold_chain_query)
    cold_results = cursor.fetchall()
    c_headers = ["Shipment ID", "Part ID", "Supplier Name", "Country", "Temp C", "Customs Status", "Delay Hrs", "Agent ID", "Intervention Time", "Action Taken"]
    print(f"{c_headers[0]:<12} | {c_headers[1]:<8} | {c_headers[2]:<25} | {c_headers[3]:<12} | {c_headers[4]:<6} | {c_headers[5]:<14} | {c_headers[6]:<9} | {c_headers[7]:<8}")
    print("-" * 110)
    for r in cold_results:
         agent_id = r[7] if r[7] else "N/A"
         print(f"{r[0]:<12} | {r[1]:<8} | {r[2]:<25} | {r[3]:<12} | {r[4]:<6.1f} | {r[5]:<14} | {r[6]:<9} | {agent_id:<8}")
        
    export_c_headers = [h.lower().replace(" ", "_") for h in c_headers]
    export_to_csv("gold_cold_chain_interventions.csv", export_c_headers, cold_results)

    conn.close()
    print("\n" + "="*80)
    print("Verification successfully executed! Consolidated analytical Gold layer datasets saved.")
    print("="*80)

if __name__ == "__main__":
    ensure_lakehouse()
    run_federated_verification()
