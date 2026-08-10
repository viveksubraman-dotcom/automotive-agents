import sqlite3
import json

def check_scenario_a():
    print("=== SCENARIO A: Part Laundering ===")
    conn = sqlite3.connect("aftersales_warranty.db")
    cursor = conn.cursor()
    cursor.execute("SELECT claim_id, approved_amount, vin FROM warranty_claims WHERE claim_id = 'CLM-0001';")
    print("warranty_claims:", cursor.fetchone())
    cursor.execute("SELECT claim_id, audit_decision FROM warranty_claim_audits WHERE claim_id = 'CLM-0001';")
    print("warranty_claim_audits:", cursor.fetchone())
    conn.close()

    conn = sqlite3.connect("sales_dealership.db")
    cursor = conn.cursor()
    cursor.execute("SELECT dealer_id, priority_coefficient FROM deal_allocation_policies WHERE dealer_id = 'DEAL-001';")
    print("deal_allocation_policies (DEAL-001):", cursor.fetchone())
    conn.close()

def check_scenario_b():
    print("=== SCENARIO B: Phantom Labor ===")
    conn = sqlite3.connect("aftersales_warranty.db")
    cursor = conn.cursor()
    cursor.execute("SELECT claim_id, labor_cost, approved_amount, vin FROM warranty_claims WHERE claim_id = 'CLM-0002';")
    print("warranty_claims:", cursor.fetchone())
    cursor.execute("SELECT claim_id, audit_decision FROM warranty_claim_audits WHERE claim_id = 'CLM-0002';")
    print("warranty_claim_audits:", cursor.fetchone())
    conn.close()

def check_scenario_c():
    print("=== SCENARIO C: Supplier Recoup ===")
    conn = sqlite3.connect("supply_chain.db")
    cursor = conn.cursor()
    cursor.execute("SELECT supplier_id, name, financial_risk_score FROM supply_suppliers WHERE supplier_id = 'SUPP-CELLX';")
    print("supply_suppliers (SUPP-CELLX):", cursor.fetchone())
    conn.close()

def check_scenario_d():
    print("=== SCENARIO D: Thermal Runaway ===")
    conn = sqlite3.connect("planning_bom.db")
    cursor = conn.cursor()
    cursor.execute("SELECT deliverable_id, status, name FROM planning_tollgate_deliverables WHERE deliverable_id = 'DEL-0014';")
    print("planning_tollgate_deliverables (DEL-0014):", cursor.fetchone())
    cursor.execute("SELECT part_id, cost, name FROM eng_bom_parts WHERE part_id = 'PART-001';")
    print("eng_bom_parts (PART-001):", cursor.fetchone())
    conn.close()

if __name__ == "__main__":
    check_scenario_a()
    check_scenario_b()
    check_scenario_c()
    check_scenario_d()
