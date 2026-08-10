#!/usr/bin/env python3
"""
Automotive Multi-Database Enterprise Synthetic Data Generator
Chronologically generates 12+ months of industry-standard, consistent, and highly-related data.
Distributes data across 8 separate SQLite databases simulating real-world operational boundaries:
1. planning_bom.db (13 tables: Product Planning, Multi-Teams, 18 Tollgates, R&D Projects, Engineering BOM)
2. supply_chain.db (3 tables: Suppliers, Shipments, Raw Pallet Warehouses)
3. manufacturing_mes.db (3 tables: Smart Plants, VIN Vehicles, Fastening Workstation Torque Logs)
4. sales_dealership.db (6 tables: Showrooms, Stock Lot, Priority Policies, Campaigns, Leads, Test Drive Surveys)
5. customer_cx.db (3 tables: Customer Master, Sentiment Support Tickets, App Links)
6. connected_vehicle_iot.db (3 tables: Sensor Telemetry, OTA Rollout Updates, Driving Habits)
7. aftersales_warranty.db (6 tables: Warranty Terms, Workshop Orders, Technician Bays, Parts Requisitions, Billing Claims, AI Claim Audits)
8. sales_finance.db (3 tables: Loan Underwriting, Contract Payments, Solvency Scores)
"""

import os
import sqlite3
import random
import math
from datetime import datetime, timedelta

DATABASES = {
    "planning_bom.db": [
        """
        CREATE TABLE planning_teams (
            team_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            focus_area TEXT NOT NULL,
            lead_role TEXT NOT NULL
        );
        """,
        """
        CREATE TABLE planning_tollgates (
            gate_number INTEGER PRIMARY KEY,
            gate_name TEXT NOT NULL,
            phase TEXT NOT NULL,
            description TEXT NOT NULL
        );
        """,
        """
        CREATE TABLE planning_programs (
            program_id TEXT PRIMARY KEY,
            program_code TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            segment TEXT NOT NULL,
            market_focus TEXT NOT NULL,
            target_launch_date TEXT NOT NULL
        );
        """,
        """
        CREATE TABLE planning_program_milestones (
            milestone_id TEXT PRIMARY KEY,
            program_id TEXT NOT NULL,
            gate_number INTEGER NOT NULL,
            target_date TEXT NOT NULL,
            actual_signoff_date TEXT,
            status TEXT NOT NULL,
            approved_by TEXT NOT NULL,
            FOREIGN KEY (program_id) REFERENCES planning_programs(program_id),
            FOREIGN KEY (gate_number) REFERENCES planning_tollgates(gate_number)
        );
        """,
        """
        CREATE TABLE planning_tollgate_deliverables (
            deliverable_id TEXT PRIMARY KEY,
            milestone_id TEXT NOT NULL,
            name TEXT NOT NULL,
            owning_team_id TEXT NOT NULL,
            status TEXT NOT NULL,
            risk_level TEXT NOT NULL,
            FOREIGN KEY (milestone_id) REFERENCES planning_program_milestones(milestone_id),
            FOREIGN KEY (owning_team_id) REFERENCES planning_teams(team_id)
        );
        """,
        """
        CREATE TABLE planning_trims (
            trim_id TEXT PRIMARY KEY,
            program_id TEXT NOT NULL,
            trim_name TEXT NOT NULL,
            battery_capacity_kwh REAL NOT NULL,
            electric_range_mi INTEGER NOT NULL,
            motor_layout TEXT NOT NULL,
            base_msrp REAL NOT NULL,
            FOREIGN KEY (program_id) REFERENCES planning_programs(program_id)
        );
        """,
        """
        CREATE TABLE planning_market_forecasts (
            forecast_id TEXT PRIMARY KEY,
            trim_id TEXT NOT NULL,
            region TEXT NOT NULL,
            projected_annual_volume INTEGER NOT NULL,
            cannibalization_risk_score REAL NOT NULL,
            FOREIGN KEY (trim_id) REFERENCES planning_trims(trim_id)
        );
        """,
        """
        CREATE TABLE rd_projects (
            rd_project_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            lead_scientist TEXT NOT NULL,
            budget REAL NOT NULL,
            stage TEXT NOT NULL
        );
        """,
        """
        CREATE TABLE rd_battery_tests (
            test_id TEXT PRIMARY KEY,
            rd_project_id TEXT NOT NULL,
            cell_batch_id TEXT NOT NULL,
            ambient_temp REAL NOT NULL,
            duration_cycles INTEGER NOT NULL,
            peak_temp REAL NOT NULL,
            degradation_rate REAL NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (rd_project_id) REFERENCES rd_projects(rd_project_id)
        );
        """,
        """
        CREATE TABLE rd_simulation_runs (
            sim_id TEXT PRIMARY KEY,
            trim_id TEXT NOT NULL,
            category TEXT NOT NULL,
            simulation_mesh_density INTEGER NOT NULL,
            drag_coefficient REAL NOT NULL,
            structural_safety_rating TEXT NOT NULL,
            FOREIGN KEY (trim_id) REFERENCES planning_trims(trim_id)
        );
        """,
        """
        CREATE TABLE eng_bom_parts (
            part_id TEXT PRIMARY KEY,
            part_number TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            supplier_code TEXT NOT NULL,
            cost REAL NOT NULL,
            weight_kg REAL NOT NULL,
            revision_code TEXT NOT NULL
        );
        """,
        """
        CREATE TABLE eng_change_orders (
            eco_id TEXT PRIMARY KEY,
            part_id TEXT NOT NULL,
            change_reason TEXT NOT NULL,
            author TEXT NOT NULL,
            release_date TEXT NOT NULL,
            safety_impact_score REAL NOT NULL,
            approval_status TEXT NOT NULL,
            FOREIGN KEY (part_id) REFERENCES eng_bom_parts(part_id)
        );
        """,
        """
        CREATE TABLE eng_vehicle_spec_mappings (
            mapping_id TEXT PRIMARY KEY,
            trim_id TEXT NOT NULL,
            part_id TEXT NOT NULL,
            quantity_per_vehicle INTEGER NOT NULL,
            FOREIGN KEY (trim_id) REFERENCES planning_trims(trim_id),
            FOREIGN KEY (part_id) REFERENCES eng_bom_parts(part_id)
        );
        """,
        """
        CREATE TABLE planning_ai_agents (
            agent_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            phase TEXT NOT NULL,
            maturity_level TEXT NOT NULL,
            description TEXT NOT NULL,
            last_status TEXT NOT NULL
        );
        """,
        """
        CREATE TABLE planning_agent_interventions (
            intervention_id TEXT PRIMARY KEY,
            agent_id TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            context TEXT NOT NULL,
            reasoning_chain TEXT NOT NULL,
            action_taken TEXT NOT NULL,
            status TEXT DEFAULT 'RELEASED_AUTONOMOUS',
            FOREIGN KEY (agent_id) REFERENCES planning_ai_agents(agent_id)
        );
        """
    ],
    "supply_chain.db": [
        """
        CREATE TABLE supply_suppliers (
            supplier_id TEXT PRIMARY KEY,
            supplier_code TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            tier_level INTEGER NOT NULL,
            country TEXT NOT NULL,
            financial_risk_score REAL NOT NULL
        );
        """,
        """
        CREATE TABLE supply_shipments (
            shipment_id TEXT PRIMARY KEY,
            part_id TEXT NOT NULL,
            supplier_id TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            batch_number TEXT NOT NULL,
            carrier TEXT NOT NULL,
            ship_date TEXT NOT NULL,
            receive_date TEXT NOT NULL,
            quality_gate_status TEXT NOT NULL,
            transit_temperature_c REAL NOT NULL,
            customs_status TEXT NOT NULL,
            delay_hours INTEGER NOT NULL,
            FOREIGN KEY (supplier_id) REFERENCES supply_suppliers(supplier_id)
        );
        """,
        """
        CREATE TABLE supply_inventory_warehouses (
            warehouse_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            city TEXT NOT NULL,
            country TEXT NOT NULL,
            max_pallet_capacity INTEGER NOT NULL,
            current_pallets INTEGER NOT NULL
        );
        """
    ],
    "manufacturing_mes.db": [
        """
        CREATE TABLE mfg_plants (
            plant_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            city TEXT NOT NULL,
            country TEXT NOT NULL,
            annual_capacity_units INTEGER NOT NULL
        );
        """,
        """
        CREATE TABLE mfg_vehicles (
            vin TEXT PRIMARY KEY,
            plant_id TEXT NOT NULL,
            program_id TEXT NOT NULL,
            trim_id TEXT NOT NULL,
            production_date TEXT NOT NULL,
            line_id TEXT NOT NULL,
            paint_code TEXT NOT NULL,
            battery_batch_id TEXT NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (plant_id) REFERENCES mfg_plants(plant_id)
        );
        """,
        """
        CREATE TABLE mfg_torque_logs (
            log_id TEXT PRIMARY KEY,
            vin TEXT NOT NULL,
            station_id TEXT NOT NULL,
            bolt_index INTEGER NOT NULL,
            target_torque REAL NOT NULL,
            actual_torque REAL NOT NULL,
            status TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (vin) REFERENCES mfg_vehicles(vin)
        );
        """
    ],
    "sales_dealership.db": [
        """
        CREATE TABLE deal_dealerships (
            dealer_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            city TEXT NOT NULL,
            region TEXT NOT NULL,
            monthly_sales_target INTEGER NOT NULL,
            floorplan_limit REAL NOT NULL
        );
        """,
        """
        CREATE TABLE deal_inventory (
            stock_id TEXT PRIMARY KEY,
            dealer_id TEXT NOT NULL,
            vin TEXT NOT NULL,
            status TEXT NOT NULL,
            arrival_date TEXT NOT NULL,
            FOREIGN KEY (dealer_id) REFERENCES deal_dealerships(dealer_id)
        );
        """,
        """
        CREATE TABLE deal_allocation_policies (
            policy_id TEXT PRIMARY KEY,
            dealer_id TEXT NOT NULL,
            allocation_tier TEXT NOT NULL,
            priority_coefficient REAL NOT NULL,
            FOREIGN KEY (dealer_id) REFERENCES deal_dealerships(dealer_id)
        );
        """,
        """
        CREATE TABLE mkt_campaigns (
            campaign_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            budget REAL NOT NULL,
            channel TEXT NOT NULL,
            country TEXT NOT NULL
        );
        """,
        """
        CREATE TABLE mkt_leads (
            lead_id TEXT PRIMARY KEY,
            campaign_id TEXT NOT NULL,
            customer_name TEXT NOT NULL,
            email TEXT NOT NULL,
            config_trim_id TEXT NOT NULL,
            estimated_fico INTEGER NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (campaign_id) REFERENCES mkt_campaigns(campaign_id)
        );
        """,
        """
        CREATE TABLE mkt_showroom_activities (
            activity_id TEXT PRIMARY KEY,
            dealer_id TEXT NOT NULL,
            lead_id TEXT NOT NULL,
            test_drive_vehicle_trim TEXT NOT NULL,
            satisfaction_score INTEGER NOT NULL,
            FOREIGN KEY (dealer_id) REFERENCES deal_dealerships(dealer_id),
            FOREIGN KEY (lead_id) REFERENCES mkt_leads(lead_id)
        );
        """
    ],
    "customer_cx.db": [
        """
        CREATE TABLE cx_customers (
            customer_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            credit_score INTEGER NOT NULL,
            country TEXT NOT NULL,
            lifecycle_stage TEXT NOT NULL
        );
        """,
        """
        CREATE TABLE cx_support_cases (
            case_id TEXT PRIMARY KEY,
            customer_id TEXT NOT NULL,
            category TEXT NOT NULL,
            complaint_text TEXT NOT NULL,
            sentiment_score REAL NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES cx_customers(customer_id)
        );
        """,
        """
        CREATE TABLE cx_registrations (
            registration_id TEXT PRIMARY KEY,
            customer_id TEXT NOT NULL,
            vin TEXT NOT NULL,
            registration_date TEXT NOT NULL,
            mobile_app_status TEXT NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES cx_customers(customer_id)
        );
        """
    ],
    "connected_vehicle_iot.db": [
        """
        CREATE TABLE connected_telemetry (
            telemetry_id INTEGER PRIMARY KEY AUTOINCREMENT,
            vin TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            speed_kmh REAL NOT NULL,
            battery_soc REAL NOT NULL,
            cell_temp REAL NOT NULL,
            odometer REAL NOT NULL,
            active_dtc TEXT,
            charging_status TEXT NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL
        );
        """,
        """
        CREATE TABLE connected_over_the_air_updates (
            ota_id TEXT PRIMARY KEY,
            vin TEXT NOT NULL,
            firmware_version TEXT NOT NULL,
            download_duration_sec INTEGER NOT NULL,
            update_status TEXT NOT NULL
        );
        """,
        """
        CREATE TABLE connected_driving_profiles (
            profile_id TEXT PRIMARY KEY,
            vin TEXT NOT NULL,
            hard_brake_incidents INTEGER NOT NULL,
            rapid_acceleration_incidents INTEGER NOT NULL,
            avg_daily_drive_time_min REAL NOT NULL
        );
        """
    ],
    "aftersales_warranty.db": [
        """
        CREATE TABLE warranty_policies (
            policy_id TEXT PRIMARY KEY,
            trim_id TEXT NOT NULL,
            duration_months INTEGER NOT NULL,
            mileage_limit REAL NOT NULL,
            coverage_percentage REAL NOT NULL
        );
        """,
        """
        CREATE TABLE aftersales_orders (
            work_order_id TEXT PRIMARY KEY,
            vin TEXT NOT NULL,
            appointment_date TEXT NOT NULL,
            odometer REAL NOT NULL,
            mechanic_name TEXT NOT NULL,
            service_type TEXT NOT NULL,
            complaint TEXT NOT NULL,
            resolution TEXT NOT NULL,
            replaced_part_id TEXT NOT NULL
        );
        """,
        """
        CREATE TABLE aftersales_appointments (
            appointment_id TEXT PRIMARY KEY,
            dealer_id TEXT NOT NULL,
            scheduled_date TEXT NOT NULL,
            bay_number INTEGER NOT NULL,
            work_order_id TEXT NOT NULL,
            FOREIGN KEY (work_order_id) REFERENCES aftersales_orders(work_order_id)
        );
        """,
        """
        CREATE TABLE aftersales_parts_requisitions (
            requisition_id TEXT PRIMARY KEY,
            work_order_id TEXT NOT NULL,
            part_id TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            stock_out_flag TEXT NOT NULL,
            FOREIGN KEY (work_order_id) REFERENCES aftersales_orders(work_order_id)
        );
        """,
        """
        CREATE TABLE warranty_claims (
            claim_id TEXT PRIMARY KEY,
            vin TEXT NOT NULL,
            work_order_id TEXT NOT NULL,
            defect_code TEXT NOT NULL,
            approved_amount REAL NOT NULL,
            parts_cost REAL NOT NULL,
            labor_cost REAL NOT NULL,
            claim_date TEXT NOT NULL,
            FOREIGN KEY (work_order_id) REFERENCES aftersales_orders(work_order_id)
        );
        """,
        """
        CREATE TABLE warranty_claim_audits (
            audit_id TEXT PRIMARY KEY,
            claim_id TEXT NOT NULL,
            rule_triggered TEXT NOT NULL,
            anomaly_probability REAL NOT NULL,
            audit_decision TEXT NOT NULL,
            FOREIGN KEY (claim_id) REFERENCES warranty_claims(claim_id)
        );
        """
    ],
    "sales_finance.db": [
        """
        CREATE TABLE finance_contracts (
            contract_id TEXT PRIMARY KEY,
            vin TEXT NOT NULL,
            customer_id TEXT NOT NULL,
            principal REAL NOT NULL,
            apr REAL NOT NULL,
            term_months INTEGER NOT NULL,
            monthly_payment REAL NOT NULL,
            origination_date TEXT NOT NULL,
            status TEXT NOT NULL
        );
        """,
        """
        CREATE TABLE finance_payments (
            payment_id TEXT PRIMARY KEY,
            contract_id TEXT NOT NULL,
            due_date TEXT NOT NULL,
            paid_date TEXT,
            amount REAL NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (contract_id) REFERENCES finance_contracts(contract_id)
        );
        """,
        """
        CREATE TABLE finance_credit_scores (
            score_id TEXT PRIMARY KEY,
            customer_id TEXT NOT NULL,
            debt_to_income_ratio REAL NOT NULL,
            bankruptcy_risk_score REAL NOT NULL,
            last_updated_date TEXT NOT NULL
        );
        """
    ]
}

# ==========================================
# 1. DATABASE SCHEMA INITIALIZATION
# ==========================================

def init_all_databases():
    print("Initializing deep federated enterprise databases...")
    for db_name, queries in DATABASES.items():
        if os.path.exists(db_name):
            os.remove(db_name)
        
        print(f"  -> Creating database: {db_name}")
        conn = sqlite3.connect(db_name)
        cursor = conn.cursor()
        for q in queries:
            cursor.execute(q)
        conn.commit()
        conn.close()

# ==========================================
# 2. STATIC/CATALOG DATA GENERATOR
# ==========================================

def generate_catalogs():
    print("Generating Master Catalogs...")
    
    # 1. Product Planning & BOM Engineering Catalog (planning_bom.db)
    conn = sqlite3.connect("planning_bom.db")
    cursor = conn.cursor()
    
    # Teams
    teams = [
        ("TEAM-01", "Product Planning & Strategy", "Milestone Tracking and Feasibility", "Product Manager"),
        ("TEAM-02", "Advanced Powertrain R&D", "Lab Battery Cell & Motor Research", "Lead Propulsion Scientist"),
        ("TEAM-03", "Vehicle Structural & Aerodynamics", "CAD Modeling and Stress Simulations", "Chief Structural Engineer"),
        ("TEAM-04", "Global Logistics & Sourcing", "Supplier Allocation and Shipping Lanes", "Sourcing Director"),
        ("TEAM-05", "Quality Compliance & MES", "Station Assembly and Torque Calibration", "MES Quality Auditor")
    ]
    cursor.executemany("INSERT INTO planning_teams VALUES (?,?,?,?)", teams)
    
    # 18 Tollgates
    tollgates = [
        (1, "Portfolio Strategy & Ideation", "STRATEGY", "Market segment target and platform opportunity assessment."),
        (2, "Business Case & Feasibility", "STRATEGY", "Initial ROI calculation, target MSRP, and capital expenditure estimation."),
        (3, "Program Charter & Kickoff", "STRATEGY", "Multidisciplinary team assignment and program charter execution."),
        (4, "Product Concept & Styling Selection", "DESIGN", "Digital clay modeling and styling selection lock."),
        (5, "Engineering BOM & Package Frozen", "DESIGN", "Packaging boundaries and initial structural BOM lock."),
        (6, "Powertrain Performance Targets", "PROPULSION", "Battery voltage, capacity, and range target signoffs."),
        (7, "Supplier Sourcing Selection", "SOURCING", "Supplier RFP audit closures and sourcing contract execution."),
        (8, "Sourcing Kickoff & Tooling Release", "SOURCING", "Stamping tooling, casting, and injection mold releases."),
        (9, "Concept Virtual Simulation Approval", "DESIGN", "FEA structural stress, CFD aerodynamic drag, and thermal simulation signoff."),
        (10, "Prototype Build Start", "PROTOTYPE", "Assembly of physical mule vehicles and test configurations."),
        (11, "Track & Environmental Testing", "PROTOTYPE", "Battery cycling chambers, track vibration, and cold/hot validation testing."),
        (12, "Engineering Change Order Freeze", "ENGINEERING", "Final design freeze, part revision locking, and regulatory safety certification."),
        (13, "Manufacturing Line Assembly Prep", "MANUFACTURING", "Smart plant station sequencing and automated robotic cell programming."),
        (14, "Quality Gate Audit & Fastening Signoff", "MANUFACTURING", "Calibration of fastening systems, pneumatic torque baseline audits."),
        (15, "Pre-Launch Marketing & Allocation", "SALES", "Dealer showroom pre-allocation and prospective web lead warm-up."),
        (16, "Volume Start of Production (SOP)", "MANUFACTURING", "Standard operation start, full manufacturing line ramp, and VIN activation."),
        (17, "Retail Delivery & App Telemetry", "SALES", "Vehicle retail handover, loan finance contract start, and mobile app linking."),
        (18, "Aftersales & Warranty Baseline", "AFTERSALES", "Review of first-month dealer repair claims and IoT diagnostic trouble codes.")
    ]
    cursor.executemany("INSERT INTO planning_tollgates VALUES (?,?,?,?)", tollgates)
    
    # Programs
    programs = [
        ("PROG-001", "AETHER-S", "Aether Sedan", "Premium EV Sedan", "Global Metro", "2025-06-01"),
        ("PROG-002", "TITAN-X", "Titan SUV", "Full-Size Family EV SUV", "North America", "2025-08-15"),
        ("PROG-003", "VULCAN-GT", "Vulcan GT", "High-Performance EV Sports Coupe", "Europe / Middle East", "2025-11-01"),
        ("PROG-004", "ZEPHYR-VAN", "Zephyr Van", "Electric Fleet Last-Mile Cargo Van", "North America / EU", "2026-09-01")
    ]
    cursor.executemany("INSERT INTO planning_programs VALUES (?,?,?,?,?,?)", programs)
    
    # Trims
    trims = [
        ("TRIM-001", "PROG-001", "Base", 75.0, 280, "RWD", 49990.00),
        ("TRIM-002", "PROG-001", "Long Range", 95.0, 370, "AWD", 58990.00),
        ("TRIM-003", "PROG-001", "Performance", 95.0, 320, "Dual-Motor AWD", 68990.00),
        ("TRIM-004", "PROG-002", "Comfort", 100.0, 300, "RWD", 64990.00),
        ("TRIM-005", "PROG-002", "Adventure AWD", 120.0, 350, "Quad-Motor AWD", 74990.00),
        ("TRIM-006", "PROG-003", "Standard", 85.0, 240, "RWD", 89990.00),
        ("TRIM-007", "PROG-003", "Track Special", 105.0, 310, "AWD", 119990.00),
        ("TRIM-008", "PROG-004", "Fleet Standard", 80.0, 180, "RWD", 42990.00)
    ]
    cursor.executemany("INSERT INTO planning_trims VALUES (?,?,?,?,?,?,?)", trims)
    
    # Market Forecasts
    forecasts = [
        ("FOR-001", "TRIM-001", "North America", 22000, 0.11),
        ("FOR-002", "TRIM-002", "North America", 35000, 0.05),
        ("FOR-003", "TRIM-003", "Europe", 15000, 0.18),
        ("FOR-004", "TRIM-004", "North America", 28000, 0.08),
        ("FOR-005", "TRIM-005", "North America", 18000, 0.12),
        ("FOR-006", "TRIM-006", "Europe", 8000, 0.25),
        ("FOR-007", "TRIM-007", "Middle East", 3500, 0.35),
        ("FOR-008", "TRIM-008", "Global Fleets", 45000, 0.02)
    ]
    cursor.executemany("INSERT INTO planning_market_forecasts VALUES (?,?,?,?,?)", forecasts)
    
    # R&D Projects
    rd_projs = [
        ("RD-001", "Next-Gen Cathode Anode Layer Stability", "Dr. Helen Vance", 3500000.0, "PHASE_3_STRESS"),
        ("RD-002", "Solid-State Polymer Testing", "Dr. Kenji Sato", 6200000.0, "PHASE_1_ELECTROCHEMICAL"),
        ("RD-003", "Aerodynamic Underbody Boundary Layer Control", "Dr. Claire Oswald", 1800000.0, "PHASE_4_WIND_TUNNEL")
    ]
    cursor.executemany("INSERT INTO rd_projects VALUES (?,?,?,?,?)", rd_projs)
    
    # Parts catalog
    parts = [
        ("PART-001", "PN-BATT-75A", "75kWh Lithium-Iron Battery Pack", "Battery", "SUPP-VOLT", 6500.0, 480.0, "REV-A"),
        ("PART-002", "PN-BATT-95B", "95kWh Nickel-Manganese Battery Pack", "Battery", "SUPP-VOLT", 8500.0, 520.0, "REV-B"),
        ("PART-003", "PN-BATT-120C", "120kWh Solid State Battery Pack", "Battery", "SUPP-CELLX", 13000.0, 580.0, "REV-A"),
        ("PART-004", "PN-MTR-RWD", "180kW PMSM Drive Motor", "Powertrain", "SUPP-ROTARY", 1800.0, 95.0, "REV-C"),
        ("PART-005", "PN-MTR-AWD", "320kW Quad-Segment Drive Motor", "Powertrain", "SUPP-ROTARY", 3400.0, 140.0, "REV-A"),
        ("PART-006", "PN-CHAS-SED", "Lightweight Aluminum Sedan Spaceframe", "Chassis", "SUPP-ALUM", 2200.0, 380.0, "REV-A"),
        ("PART-007", "PN-CHAS-SUV", "High-Strength Steel SUV Ladder Frame", "Chassis", "SUPP-STEELEX", 3100.0, 510.0, "REV-B"),
        ("PART-008", "PN-INV-800V", "800V Silicon Carbide Inverter", "Power Electronics", "SUPP-INDUCT", 1200.0, 24.0, "REV-A")
    ]
    cursor.executemany("INSERT INTO eng_bom_parts VALUES (?,?,?,?,?,?,?,?)", parts)
    
    # Vehicle Spec Mappings
    mappings = [
        ("MAP-001", "TRIM-001", "PART-001", 1),
        ("MAP-002", "TRIM-001", "PART-004", 1),
        ("MAP-003", "TRIM-001", "PART-006", 1),
        ("MAP-004", "TRIM-001", "PART-008", 1),
        ("MAP-005", "TRIM-002", "PART-002", 1),
        ("MAP-006", "TRIM-002", "PART-005", 1),
        ("MAP-007", "TRIM-002", "PART-006", 1),
        ("MAP-008", "TRIM-002", "PART-008", 1),
        ("MAP-009", "TRIM-005", "PART-003", 1),
        ("MAP-010", "TRIM-005", "PART-005", 2),
        ("MAP-011", "TRIM-005", "PART-007", 1),
        ("MAP-012", "TRIM-005", "PART-008", 2)
    ]
    cursor.executemany("INSERT INTO eng_vehicle_spec_mappings VALUES (?,?,?,?)", mappings)
    
    # 8 Specialized AI Agents
    agents = [
        ("AGT-01", "Regulatory Conformance Engine", "Project Kick Off", "L1", "Automated verification of regional emission standards and safety compliance requirements.", "IDLE"),
        ("AGT-02", "Strategic Cost Modeler", "Project Kick Off", "L2", "Predictive cost estimation for vehicle bills of materials based on global supplier pricing trends.", "IDLE"),
        ("AGT-03", "Procurement Synergy Finder", "Engineering", "L2", "Sourcing optimizer that scans global supplier networks to identify cost synergy and alternative logistics routings.", "IDLE"),
        ("AGT-04", "Safety Traceability Watchdog", "Engineering", "L2", "Continuous monitoring of component specifications and assembly line fastening data for safety compliance.", "IDLE"),
        ("AGT-05", "Failure Root Cause Predictor", "Validation", "L2", "Bayesian diagnostics engine correlating vehicle road telemetry with manufacturing fastening torque logs to predict field failures.", "IDLE"),
        ("AGT-06", "Autonomous Assembly Optimizer", "Validation", "L3", "Closed-loop system adjusting robotic workcell speed and diagnostic testing frequency based on real-time torque deviations.", "IDLE"),
        ("AGT-07", "Connected Thermal Twin Agent", "Production & Controls", "L3", "Autonomous virtual twin of active vehicles triggering live OTA cooling patches and charging parameter adjustments on heat anomalies.", "IDLE"),
        ("AGT-08", "Warranty Claim Auditor", "Production & Controls", "L2", "LLM-driven claim auditor verifying workshop orders, telemetry logs, and manufacturing histories to detect claim fraud or recall targets.", "IDLE")
    ]
    cursor.executemany("INSERT INTO planning_ai_agents VALUES (?,?,?,?,?,?)", agents)
    
    conn.commit()
    conn.close()
    
    # 2. Supply Chain directory (supply_chain.db)
    conn = sqlite3.connect("supply_chain.db")
    cursor = conn.cursor()
    suppliers = [
        ("SUPP-VOLT", "SUPP-VOLT", "Volt Storage Corp", 1, "USA", 0.15),
        ("SUPP-CELLX", "SUPP-CELLX", "CellX Technologies", 1, "Japan", 0.22),
        ("SUPP-ROTARY", "SUPP-ROTARY", "Rotary Drive Motors", 1, "Germany", 0.08),
        ("SUPP-ALUM", "SUPP-ALUM", "Apex Aluminum Alloys", 2, "Canada", 0.31),
        ("SUPP-STEELEX", "SUPP-STEELEX", "SteelEx Structures", 2, "USA", 0.18),
        ("SUPP-INDUCT", "SUPP-INDUCT", "Inductance Power Corp", 1, "South Korea", 0.12),
        ("SUPP-IONIC", "SUPP-IONIC", "Ionic Technologies GmbH", 1, "Germany", 0.05)
    ]
    cursor.executemany("INSERT INTO supply_suppliers VALUES (?,?,?,?,?,?)", suppliers)
    
    warehouses = [
        ("WH-DETROIT", "Detroit Inbound Logistics Center", "Detroit", "USA", 12000, 3500),
        ("WH-MUNICH", "Munich Component Sourcing Hub", "Munich", "Germany", 6000, 1100)
    ]
    cursor.executemany("INSERT INTO supply_inventory_warehouses VALUES (?,?,?,?,?,?)", warehouses)
    conn.commit()
    conn.close()
    
    # 3. Smart Factories (manufacturing_mes.db)
    conn = sqlite3.connect("manufacturing_mes.db")
    cursor = conn.cursor()
    plants = [
        ("PLANT-DET", "Detroit Smart Assembly Center", "Detroit", "USA", 150000),
        ("PLANT-MUN", "Munich Gigafactory", "Munich", "Germany", 100000)
    ]
    cursor.executemany("INSERT INTO mfg_plants VALUES (?,?,?,?,?)", plants)
    conn.commit()
    conn.close()
    
    # 4. Dealership Network (sales_dealership.db)
    conn = sqlite3.connect("sales_dealership.db")
    cursor = conn.cursor()
    dealerships = [
        ("DEAL-001", "Apex EV Chicago", "Chicago", "Midwest", 45, 10000000.0),
        ("DEAL-002", "Pacifica Motors San Jose", "San Jose", "West Coast", 65, 15000000.0),
        ("DEAL-003", "Metropolitan Auto NY", "New York", "Northeast", 55, 12500000.0),
        ("DEAL-004", "Lone Star EV Austin", "Austin", "South", 50, 11000000.0),
        ("DEAL-005", "Bavarian Electro Munich", "Munich", "Europe-Central", 40, 9500000.0),
        ("DEAL-006", "Cote d'Azur Prestige Nice", "Nice", "Europe-South", 25, 7500000.0),
        ("DEAL-007", "Seine Electric Paris", "Paris", "Europe-West", 35, 9000000.0)
    ]
    cursor.executemany("INSERT INTO deal_dealerships VALUES (?,?,?,?,?,?)", dealerships)
    
    policies = [
        ("POL-001", "DEAL-001", "TIER_A_HIGH_VELOCITY", 1.25),
        ("POL-002", "DEAL-002", "TIER_A_HIGH_VELOCITY", 1.45),
        ("POL-003", "DEAL-003", "TIER_A_HIGH_VELOCITY", 1.30),
        ("POL-004", "DEAL-004", "TIER_B_STANDARD", 1.00),
        ("POL-005", "DEAL-005", "TIER_B_STANDARD", 1.05),
        ("POL-006", "DEAL-006", "TIER_C_LIMITED", 0.75),
        ("POL-007", "DEAL-007", "TIER_B_STANDARD", 0.95)
    ]
    cursor.executemany("INSERT INTO deal_allocation_policies VALUES (?,?,?,?)", policies)
    
    campaigns = [
        ("CAMP-001", "Launch Alpha Electrification", 1200000.0, "DIGITAL_OTT", "USA"),
        ("CAMP-002", "Next-Gen Family Offgrid Adventure", 850000.0, "CONNECTED_TV", "USA"),
        ("CAMP-003", "Europe Performance Grand Tourer", 650000.0, "DIGITAL_SOCIAL", "EU"),
        ("CAMP-004", "Fleet Logistics Sustainability Project", 450000.0, "B2B_SEARCH", "Global")
    ]
    cursor.executemany("INSERT INTO mkt_campaigns VALUES (?,?,?,?,?)", campaigns)
    conn.commit()
    conn.close()
    
    # 5. Aftersales (aftersales_warranty.db)
    conn = sqlite3.connect("aftersales_warranty.db")
    cursor = conn.cursor()
    policies = [
        ("WARR-001", "TRIM-001", 60, 60000.0, 1.00),
        ("WARR-002", "TRIM-002", 60, 60000.0, 1.00),
        ("WARR-003", "TRIM-003", 60, 60000.0, 1.00),
        ("WARR-004", "TRIM-004", 48, 50000.0, 1.00),
        ("WARR-005", "TRIM-005", 48, 50000.0, 1.00),
        ("WARR-006", "TRIM-006", 36, 36000.0, 1.00),
        ("WARR-007", "TRIM-007", 36, 36000.0, 1.00),
        ("WARR-008", "TRIM-008", 120, 150000.0, 1.00)
    ]
    cursor.executemany("INSERT INTO warranty_policies VALUES (?,?,?,?,?)", policies)
    conn.commit()
    conn.close()

    # 6. Customer Master Profiles (customer_cx.db)
    conn = sqlite3.connect("customer_cx.db")
    cursor = conn.cursor()
    names = [
        "Alexander Wright", "Sophia Martinez", "Marcus Vance", "Olivia Tanaka", "Liam O'Connor",
        "Emma Watson", "Ethan Hunt", "Amara Okafor", "Lucas Schmidt", "Chloe Dubois",
        "Viktor Ivanov", "Isabella Rossi", "Kenji Sato", "Elena Petrova", "Mateo Garcia",
        "Ava Thompson", "Gabriel Silva", "Zoe Jenkins", "Ryan Reynolds", "Clara Oswald"
    ]
    last_names = [
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez",
        "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore"
    ]
    customers = []
    for i in range(1, 501):
        c_id = f"CUST-{i:03d}"
        fullname = f"{random.choice(names)} {random.choice(last_names)}"
        email = f"{fullname.lower().replace(' ', '.')}@example.com"
        phone = f"+1-{random.randint(200,999)}-{random.randint(200,999)}-{random.randint(1000,9999)}"
        credit_score = random.randint(580, 850)
        country = "USA" if random.random() > 0.3 else "Germany" if random.random() > 0.5 else "France"
        stage = random.choice(["LEAD", "RESERVED", "OWNER", "REPEATED_BUYER"])
        customers.append((c_id, fullname, email, phone, credit_score, country, stage))
    cursor.executemany("INSERT INTO cx_customers VALUES (?,?,?,?,?,?,?)", customers)
    conn.commit()
    conn.close()

# ==========================================
# 3. PHYSICS THERMODYNAMIC SIMULATOR
# ==========================================

def run_euler_battery_simulation(ambient_temp, speed, initial_soc, duration_steps=10):
    dt = 1.0 # minute steps
    soc = initial_soc
    temp = ambient_temp
    
    R = 0.015       # Ohms resistance
    alpha = 0.0018  # Joule heat coefficient
    k_cool = 0.08   # Cooling loop index
    
    temp_profile = []
    soc_profile = []
    I = (speed / 15.0) + random.uniform(-1.0, 1.0)
    I = max(0.0, I)
    
    for _ in range(duration_steps):
        ds_dt = -I * 0.08
        soc = soc + ds_dt * dt
        soc = max(0.0, min(100.0, soc))
        
        dT_dt = alpha * (I**2) * R - k_cool * (temp - ambient_temp)
        temp = temp + dT_dt * dt
        
        temp_profile.append(temp)
        soc_profile.append(soc)
        
    return soc_profile, temp_profile

# ==========================================
# 4. CHRONOLOGICAL DATA POPULATION LOOP
# ==========================================

def generate_chronological_data():
    print("Starting chronological multi-system enterprise loop...")
    
    # Cache references to link tables across files
    conn_bom = sqlite3.connect("planning_bom.db")
    cursor_bom = conn_bom.cursor()
    cursor_bom.execute("SELECT trim_id, program_id, base_msrp FROM planning_trims")
    trims_cache = cursor_bom.fetchall()
    cursor_bom.execute("SELECT part_id, cost FROM eng_bom_parts")
    parts_cache = cursor_bom.fetchall()
    cursor_bom.execute("SELECT team_id FROM planning_teams")
    teams_cache = [x[0] for x in cursor_bom.fetchall()]
    cursor_bom.execute("SELECT gate_number, gate_name FROM planning_tollgates")
    gates_cache = cursor_bom.fetchall()
    conn_bom.close()
    
    conn_cx = sqlite3.connect("customer_cx.db")
    cursor_cx = conn_cx.cursor()
    cursor_cx.execute("SELECT customer_id, credit_score FROM cx_customers")
    customers_cache = cursor_cx.fetchall()
    conn_cx.close()
    
    conn_sales = sqlite3.connect("sales_dealership.db")
    cursor_sales = conn_sales.cursor()
    cursor_sales.execute("SELECT dealer_id FROM deal_dealerships")
    dealers_cache = [x[0] for x in cursor_sales.fetchall()]
    cursor_sales.execute("SELECT campaign_id FROM mkt_campaigns")
    campaigns_cache = [x[0] for x in cursor_sales.fetchall()]
    conn_sales.close()
    
    # Establish connections to all active OLTP databases
    db_conns = {
        name: sqlite3.connect(name) for name in DATABASES.keys() if name not in ["planning_bom.db"]
    }
    db_cursors = {name: conn.cursor() for name, conn in db_conns.items()}
    
    # Establish local connection for planning db updates
    conn_planning = sqlite3.connect("planning_bom.db")
    cursor_planning = conn_planning.cursor()
    
    start_date = datetime(2025, 6, 1, 0, 0, 0)
    vin_counter = 100000000
    mfg_count_per_month = 100
    
    shipment_counter = 1
    test_counter = 1
    eco_counter = 1
    lead_counter = 1
    claim_counter = 1
    order_counter = 1
    contract_counter = 1
    payment_counter = 1
    score_counter = 1
    sim_counter = 1
    milestone_counter = 1
    deliverable_counter = 1
    appointment_counter = 1
    req_counter = 1
    audit_counter = 1
    ota_counter = 1
    profile_counter = 1
    
    active_vehicles = [] # List of (VIN, TrimID, ProgramID, ProductionDate, BatteryBatch, HasDefect)
    active_contracts = [] # List of contracts to generate payments
    
    # 18 Tollgate tracking schedules
    # (Program ID -> list of gate progress per month)
    prog_gates = {
        "PROG-001": [15, 16, 17, 18, 18, 18, 18, 18, 18, 18, 18, 18],
        "PROG-002": [10, 11, 12, 13, 14, 15, 16, 17, 18, 18, 18, 18],
        "PROG-003": [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16],
        "PROG-004": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
    }
    
    # Map gate numbers to target teams for deliverables
    gate_team_map = {
        1: "TEAM-01", 2: "TEAM-01", 3: "TEAM-01",
        4: "TEAM-03", 5: "TEAM-03",
        6: "TEAM-02",
        7: "TEAM-04", 8: "TEAM-04",
        9: "TEAM-03",
        10: "TEAM-05", 11: "TEAM-02",
        12: "TEAM-03",
        13: "TEAM-05", 14: "TEAM-05",
        15: "TEAM-04",
        16: "TEAM-05",
        17: "TEAM-01", 18: "TEAM-01"
    }
    
    for month_idx in range(12):
        month_date = start_date + timedelta(days=30 * month_idx)
        month_str = month_date.strftime("%Y-%m-%d")
        print(f"  -> Simulating Month {month_idx + 1}/12: {month_date.strftime('%B %Y')}")
        
        # 1. Product Planning & 18 Tollgates Progress (planning_bom.db)
        for prog_id, gates in prog_gates.items():
            target_gate = gates[month_idx]
            
            # Populate milestones and deliverables up to this target gate
            for g_num in range(1, target_gate + 1):
                # Check if milestone already exists
                cursor_planning.execute("""
                    SELECT milestone_id FROM planning_program_milestones 
                    WHERE program_id = ? AND gate_number = ?
                """, (prog_id, g_num))
                exists = cursor_planning.fetchone()
                
                if not exists:
                    ms_id = f"MS-{milestone_counter:04d}"
                    milestone_counter += 1
                    target_d = (start_date + timedelta(days=g_num * 25)).strftime("%Y-%m-%d")
                    signoff_d = (datetime.strptime(target_d, "%Y-%m-%d") + timedelta(days=random.randint(-3, 3))).strftime("%Y-%m-%d")
                    status = "APPROVED" if g_num < target_gate or month_idx > 0 else "IN_REVIEW"
                    approved_by = "Chief Eng " + random.choice(["Richards", "Tanaka", "Schmidt"])
                    
                    cursor_planning.execute("INSERT INTO planning_program_milestones VALUES (?,?,?,?,?,?,?)", (
                        ms_id, prog_id, g_num, target_d, signoff_d if status == "APPROVED" else None, status, approved_by
                    ))
                    
                    # Add Gate Deliverable
                    del_id = f"DEL-{deliverable_counter:04d}"
                    deliverable_counter += 1
                    g_name = next(x[1] for x in gates_cache if x[0] == g_num)
                    del_name = f"Deliverable validation documentation for gate: {g_name}"
                    owning_t = gate_team_map[g_num]
                    
                    risk = "LOW"
                    if month_idx == 4 and prog_id == "PROG-002" and g_num == 12:
                        risk = "HIGH" # Highlighted battery risk gate in October 2025
                    
                    cursor_planning.execute("INSERT INTO planning_tollgate_deliverables VALUES (?,?,?,?,?,?)", (
                        del_id, ms_id, del_name, owning_t, "COMPLETED" if status == "APPROVED" else "PENDING", risk
                    ))
                    
        # 2. Supply Chain (shipments, vendor risk and raw logistics)
        for part in parts_cache:
            p_id, cost = part
            supp_code = "SUPP-VOLT" if p_id.startswith("PART-001") or p_id.startswith("PART-002") else "SUPP-CELLX" if p_id.startswith("PART-003") else "SUPP-ROTARY"
            
            # Sourcing quantities
            qty = random.randint(120, 200)
            batch_num = f"BATCH-{month_idx:02d}-{p_id.split('-')[1]}"
            q_status = "PASS"
            
            # Defaults for expanded cold-chain columns
            temp_c = 15.5
            cust_status = "CLEARED"
            delay_h = 0
            
            # Sourcing defect injection: battery parts in October 2025 (Month 5)
            if month_idx == 4 and p_id in ["PART-001", "PART-002"]: 
                q_status = "WARNING_MARGINAL"
                
            ship_id = f"SHIP-{shipment_counter:04d}"
            shipment_counter += 1
            while ship_id in ["SHIP-0045", "SHIP-0046"]:
                ship_id = f"SHIP-{shipment_counter:04d}"
                shipment_counter += 1
            ship_date = month_date + timedelta(days=random.randint(1, 4))
            recv_date = month_date + timedelta(days=random.randint(5, 8))
            
            if month_idx == 4 and p_id == "PART-001":
                # Forcing SHIP-0045 as the breached cargo
                ship_id = "SHIP-0045"
                batch_num = "BATCH-04-PART1-BREACHED"
                temp_c = 28.5
                cust_status = "DELAYED"
                delay_h = 72
                
                # Insert the breached shipment
                db_cursors["supply_chain.db"].execute("INSERT INTO supply_shipments VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", (
                    ship_id, p_id, supp_code, qty, batch_num, "APEX-LOGISTICS", 
                    ship_date.strftime("%Y-%m-%d"), recv_date.strftime("%Y-%m-%d"), q_status,
                    temp_c, cust_status, delay_h
                ))
                
                # Insert the backup re-routed shipment from SUPP-IONIC
                backup_ship_id = "SHIP-0046"
                backup_qty = qty
                backup_batch = "BATCH-04-PART1-RE-ROUTE"
                backup_ship_date = month_date + timedelta(days=5)
                backup_recv_date = month_date + timedelta(days=7)
                
                db_cursors["supply_chain.db"].execute("INSERT INTO supply_shipments VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", (
                    backup_ship_id, p_id, "SUPP-IONIC", backup_qty, backup_batch, "DHL-EXPRESS-GERMANY", 
                    backup_ship_date.strftime("%Y-%m-%d"), backup_recv_date.strftime("%Y-%m-%d"), "PASS",
                    14.8, "CLEARED", 0
                ))
            else:
                db_cursors["supply_chain.db"].execute("INSERT INTO supply_shipments VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", (
                    ship_id, p_id, supp_code, qty, batch_num, "APEX-LOGISTICS", 
                    ship_date.strftime("%Y-%m-%d"), recv_date.strftime("%Y-%m-%d"), q_status,
                    temp_c, cust_status, delay_h
                ))
                
        if month_idx == 4:
            # Log chronological AI Interventions and update agent statuses in October 2025
            interventions = [
                (
                    "INT-0001",
                    "AGT-03",
                    "2025-10-12 14:32:05",
                    "Cold-chain temperature deviation and customs hold detected on Battery Cell shipment SHIP-0045 from Volt Storage Corp (SUPP-VOLT).",
                    """[
  "Step 1: Monitoring active shipments. Shipment SHIP-0045 from supplier SUPP-VOLT carries PART-001 (75kWh Battery Pack) in transit.",
  "Step 2: Thermal sensor threshold breached. Integrated cargo IoT telematics reports ambient temperature inside shipping container is 28.5°C, exceeding safety limit of 20.0°C. Risk of battery pre-degradation.",
  "Step 3: Logistics status check. US customs reports status HELD_IN_CUSTOMS with a predicted delay of 72 hours.",
  "Step 4: Production risk analysis. Detroit Assembly Center (PLANT-DET) has only 4 days of safety stock for PART-001. A delay of 72 hours + 28.5°C thermal warning means this batch will fail incoming QA, causing a critical assembly line halt (OEE loss predicted at $120,000/hour).",
  "Step 5: Querying database for alternative approved suppliers. Found SUPP-IONIC (Germany) with tier_level=1, financial_risk_score=0.05, and stock of equivalent battery modules (PART-001 compatible).",
  "Step 6: Executing automated re-routing logic. Executing secure emergency transaction: placing order for 150 units with Ionic Technologies GmbH (SUPP-IONIC) for express air freight.",
  "Step 7: Creating backup shipment SHIP-0046 with carrier DHL-EXPRESS-GERMANY. Expected transit temperature 14.8°C (with active cooling telemetry verified)."
]""",
                    "Placed emergency order with supplier SUPP-IONIC (Germany) for equivalent units of PART-001. Generated re-routed shipment SHIP-0046 via DHL-EXPRESS-GERMANY to bypass Detroit line-halt risk."
                ),
                (
                    "INT-0002",
                    "AGT-04",
                    "2025-10-18 09:15:00",
                    "Pneumatic fastening tool calibration drift detected on manufacturing LINE-B at Station BOLT-STN-04.",
                    """[
  "Step 1: Performing continuous analytical sweep of workstation torque logs in manufacturing_mes.db.",
  "Step 2: Isolating statistical outliers. Workstation BOLT-STN-04 on Assembly LINE-B reports severe under-tightening deviation on bolt index 4. Actual torque values are hovering around 38.0 Nm, compared to the target torque parameter of 55.0 Nm (tolerance band: 50.5 - 59.5 Nm).",
  "Step 3: Mapping affected VIN scope. Identified 35 vehicles assembled on LINE-B during the calibration drift period (Month 5/October 2025) carrying battery batch BATT-OCT-25B.",
  "Step 4: Elevating risk level. Loose structural fasteners on the battery pack enclosure can cause structural shifting, leading to high-resistance contacts or cooling channel deformation under stress.",
  "Step 5: Logging defect trigger in MES database. Flagging affected VIN list and dispatching automated maintenance alert to recalibrate Station BOLT-STN-04 fastening tool.",
  "Step 6: Handing over diagnostic payload to Failure Root Cause Predictor (AGT-05) for live road telemetry correlation."
]""",
                    "Flagged 35 affected vehicles in mfg_vehicles, triggered maintenance ticket for Station BOLT-STN-04 tool recalibration, and transferred telemetry trace list to Failure Root Cause Predictor (AGT-05)."
                ),
                (
                    "INT-0003",
                    "AGT-05",
                    "2025-10-19 11:22:40",
                    "Bayesian diagnostic analysis of road telemetry DTC alerts correlating with manufacturing LINE-B torque failures.",
                    """[
  "Step 1: Received affected VIN scope and battery batch BATT-OCT-25B from Safety Traceability Watchdog (AGT-04).",
  "Step 2: Running federated query joining MES assembly data with connected_vehicle_iot.db sensor streams.",
  "Step 3: Finding correlations. Active vehicles on the road from batch BATT-OCT-25B show high-frequency thermodynamic heating curves (cell temperatures spiking to 64.0°C during driving).",
  "Step 4: DTC analysis. Querying connected_telemetry reveals active Diagnostic Trouble Codes (DTC) P0A7F (Battery Pack Deterioration) and P1A10 (Cooling Loop Inefficiency) logged across multiple affected VINs.",
  "Step 5: Applying Bayesian network prediction model. The probability of joint fault given torque under-tightening P(ThermalRunaway|LowTorque) is computed at 0.98. This confirms a systemic manufacturing defect rather than localized consumer driving strain.",
  "Step 6: Dispatching autonomous mitigation. Instructing aftersales_warranty.db to reject standard warranty dealer payouts for these specific claims under code 'AUDIT_REJECTED_RECALL_MAPPED' and initiating automated proactive recall campaign."
]""",
                    "Coordinated with Warranty Claim Auditor to flag claims under recall rules, auto-assigned 'AUDIT_REJECTED_RECALL_MAPPED' status, and queued proactive service appointment notifications for 35 customer VINs."
                )
            ]
            cursor_planning.executemany("INSERT INTO planning_agent_interventions (intervention_id, agent_id, timestamp, context, reasoning_chain, action_taken) VALUES (?,?,?,?,?,?)", interventions)
            cursor_planning.execute("UPDATE planning_ai_agents SET last_status = 'INTERVENTION_EXECUTED' WHERE agent_id IN ('AGT-03', 'AGT-04', 'AGT-05')")

            
        # Update raw inventory warehouses
        db_cursors["supply_chain.db"].execute("UPDATE supply_inventory_warehouses SET current_pallets = MIN(max_pallet_capacity, current_pallets + 120) WHERE warehouse_id = 'WH-DETROIT'")
        db_cursors["supply_chain.db"].execute("UPDATE supply_inventory_warehouses SET current_pallets = MIN(max_pallet_capacity, current_pallets + 80) WHERE warehouse_id = 'WH-MUNICH'")

        # 3. R&D stress runs and wind tunnel structural simulations (planning_bom.db)
        for _ in range(2):
            test_id = f"RDT-{test_counter:04d}"
            test_counter += 1
            cell_batch = f"RD-CELL-{random.randint(100, 999)}"
            dur = random.choice([50, 100])
            amb = random.choice([25.0, 45.0])
            
            _, temp_curve = run_euler_battery_simulation(amb, 80.0, 100.0, 5)
            peak_t = max(temp_curve)
            deg_rate = 0.005 if peak_t < 60.0 else 0.022
            status = "PASS" if peak_t < 62.0 else "FAIL_THERMAL_LIMIT"
            
            cursor_planning.execute("INSERT INTO rd_battery_tests VALUES (?,?,?,?,?,?,?,?)", (
                test_id, "RD-001", cell_batch, amb, dur, round(peak_t, 2), round(deg_rate, 4), status
            ))
            
        if random.random() > 0.6:
            sim_id = f"SIM-{sim_counter:03d}"
            sim_counter += 1
            ref_trim = random.choice(trims_cache)[0]
            cursor_planning.execute("INSERT INTO rd_simulation_runs VALUES (?,?,?,?,?,?)", (
                sim_id, ref_trim, "AERODYNAMIC_DRAG", 1200000, round(random.uniform(0.21, 0.28), 3), "5_STAR"
            ))
            
        # Engineering Change Orders (ECOs)
        if random.random() > 0.5:
            eco_id = f"ECO-{eco_counter:03d}"
            eco_counter += 1
            ref_part = random.choice(parts_cache)[0]
            cursor_planning.execute("INSERT INTO eng_change_orders VALUES (?, ?, ?, ?, ?, ?, ?)", (
                eco_id, ref_part, "Upgrade cell structural isolation tabs to prevent high temperature thermal propagation.", 
                "Lead Designer Richards", (month_date + timedelta(days=14)).strftime("%Y-%m-%d"), 
                round(random.uniform(1.2, 4.5), 2), "APPROVED"
            ))
            
        # 4. Manufacturing MES assemblies & pneumatic fastening logs
        month_vins = []
        for _ in range(mfg_count_per_month):
            trim = random.choice(trims_cache)
            t_id, p_id, msrp = trim
            vin = f"1AGY{p_id.split('-')[1]}D{random.choice(['A','B'])}E{vin_counter}"
            vin_counter += 1
            month_vins.append(vin)
            
            mfg_day = month_date + timedelta(days=random.randint(1, 28))
            paint = random.choice(["Chrono Red", "Liquid Silver", "Apex White", "Cosmic Gray"])
            line = random.choice(["LINE-A", "LINE-B"])
            
            has_torque_defect = False
            batt_batch = f"BATT-{month_idx:02d}-B"
            if month_idx == 4 and line == "LINE-B" and random.random() < 0.35: # October 2025 Line B Battery Issue
                has_torque_defect = True
                batt_batch = "BATT-OCT-25B"
                
            db_cursors["manufacturing_mes.db"].execute("INSERT INTO mfg_vehicles VALUES (?,?,?,?,?,?,?,?,?)", (
                vin, "PLANT-DET", p_id, t_id, mfg_day.strftime("%Y-%m-%d"), line, paint, batt_batch, "COMPLETED"
            ))
            
            # Fastening torque profiles (5 stations)
            for bolt in range(1, 6):
                log_id = f"TLOG-{vin}-{bolt}"
                target_torque = 55.0
                actual_torque = random.gauss(55.0, 1.1)
                t_status = "PASS"
                if has_torque_defect and bolt == 4:
                    actual_torque = random.gauss(38.0, 1.5) # severe under-tightening defect injected
                    t_status = "FAIL"
                elif actual_torque < 50.5 or actual_torque > 59.5:
                    t_status = "FAIL"
                    
                db_cursors["manufacturing_mes.db"].execute("INSERT INTO mfg_torque_logs VALUES (?,?,?,?,?,?,?,?)", (
                    log_id, vin, "BOLT-STN-04" if bolt == 4 else f"BOLT-STN-0{bolt}",
                    bolt, target_torque, round(actual_torque, 2), t_status,
                    (mfg_day + timedelta(hours=random.randint(1, 4))).strftime("%Y-%m-%d %H:%M:%S")
                ))
                
            active_vehicles.append((vin, t_id, p_id, mfg_day, batt_batch, has_torque_defect))
            
        # 5. Dealership Inventory showroom allotments and configurations (sales_dealership.db)
        for vin in month_vins:
            dealer = random.choice(dealers_cache)
            stock_id = f"STK-{vin[-8:]}"
            db_cursors["sales_dealership.db"].execute("INSERT INTO deal_inventory VALUES (?,?,?,?,?)", (
                stock_id, dealer, vin, "ON_LOT", (month_date + timedelta(days=random.randint(1, 2))).strftime("%Y-%m-%d")
            ))
            
        # Marketing configurator leads & showroom activities
        for _ in range(35):
            lead_id = f"LEAD-{lead_counter:04d}"
            lead_counter += 1
            trim = random.choice(trims_cache)
            camp = random.choice(campaigns_cache)
            email_slug = f"lead_{lead_id}@example.com"
            created_dt = (month_date + timedelta(days=random.randint(3, 25))).strftime("%Y-%m-%d")
            
            db_cursors["sales_dealership.db"].execute("INSERT INTO mkt_leads VALUES (?,?,?,?,?,?,?,?)", (
                lead_id, camp, f"Client {random.randint(100, 999)}", email_slug, trim[0],
                random.randint(620, 810), "QUALIFIED", created_dt
            ))
            
            if random.random() > 0.4:
                act_id = f"ACT-{lead_id}"
                db_cursors["sales_dealership.db"].execute("INSERT INTO mkt_showroom_activities VALUES (?,?,?,?,?)", (
                    act_id, random.choice(dealers_cache), lead_id, trim[0], random.randint(3, 5)
                ))
                
        # 6. Retail Handover, Mobile App handshake, Underwritings and monthly payment ledgers (customer_cx.db, sales_finance.db)
        vins_to_sell = random.sample(month_vins, k=int(len(month_vins) * 0.75))
        
        # Connect explicitly to Customer Master db to record app linkage
        conn_customer = sqlite3.connect("customer_cx.db")
        cursor_customer = conn_customer.cursor()
        
        for vin in vins_to_sell:
            v_info = next(x for x in active_vehicles if x[0] == vin)
            v_vin, trim_id, prog_id, mfg_day, batt_batch, has_defect = v_info
            
            # Fetch trim MSRP
            trim_details = next(x for x in trims_cache if x[0] == trim_id)
            msrp = trim_details[2]
            
            customer = random.choice(customers_cache)
            cust_id, credit_score = customer
            
            sale_date = mfg_day + timedelta(days=random.randint(3, 10))
            sale_date_str = sale_date.strftime("%Y-%m-%d")
            
            # Registration
            reg_id = f"REG-{vin[-8:]}"
            cursor_customer.execute("INSERT INTO cx_registrations VALUES (?,?,?,?,?)", (
                reg_id, cust_id, vin, sale_date_str, "ACTIVE"
            ))
            
            # Finance Contracts
            contract_id = f"CON-{vin[-8:]}"
            principal = msrp * 0.9
            apr = 0.045 if credit_score > 750 else 0.069 if credit_score > 650 else 0.095
            term = 60
            monthly_rate = apr / 12.0
            payment = principal * (monthly_rate * (1 + monthly_rate)**term) / (((1 + monthly_rate)**term) - 1)
            
            db_cursors["sales_finance.db"].execute("INSERT INTO finance_contracts VALUES (?,?,?,?,?,?,?,?,?)", (
                contract_id, vin, cust_id, round(principal, 2), round(apr, 4), term, round(payment, 2),
                sale_date_str, "ACTIVE"
            ))
            
            # Bureau updates
            score_id = f"SCR-{score_counter:05d}"
            score_counter += 1
            db_cursors["sales_finance.db"].execute("INSERT INTO finance_credit_scores VALUES (?,?,?,?,?)", (
                score_id, cust_id, round(random.uniform(0.18, 0.48), 2), round(random.uniform(0.01, 0.35), 2), sale_date_str
            ))
            
            # Flag showroom inventory as sold
            db_cursors["sales_dealership.db"].execute("UPDATE deal_inventory SET status = 'SOLD' WHERE vin = ?", (vin,))
            
            active_contracts.append({
                "id": contract_id, "payment": payment, "orig_date": sale_date, "credit_score": credit_score
            })
            
            # Pre-add standard support case (representing L1/L2 CX tracking)
            if has_defect and random.random() > 0.5:
                case_id = f"CASE-{vin[-8:]}"
                cursor_customer.execute("INSERT INTO cx_support_cases VALUES (?,?,?,?,?,?)", (
                    case_id, cust_id, "VEHICLE_THERMAL_ALERT", 
                    "My dashboard is constantly showing a battery heating warning during charging. Please advise.", 
                    -0.85, "OPEN"
                ))
            
        conn_customer.commit()
        conn_customer.close()
        
        # 7. Connected Vehicle IoT Stream (connected_vehicle_iot.db)
        # Fetch sold cars registered
        conn_customer = sqlite3.connect("customer_cx.db")
        cursor_customer = conn_customer.cursor()
        cursor_customer.execute("SELECT vin, registration_date FROM cx_registrations")
        registered_vins = cursor_customer.fetchall()
        conn_customer.close()
        
        telemetry_batch = []
        for r_vin, reg_date_str in registered_vins:
            reg_date = datetime.strptime(reg_date_str, "%Y-%m-%d")
            days_active = (month_date - reg_date).days
            if days_active < 0:
                continue
                
            v_info = next((x for x in active_vehicles if x[0] == r_vin), None)
            has_defect = v_info[5] if v_info else False
            
            odometer = (month_idx * 1350) + random.uniform(10, 200)
            
            # High-frequency telematics (6-12 telemetry reports per month)
            for _ in range(random.randint(6, 12)):
                log_time = month_date + timedelta(days=random.randint(1, 28), hours=random.randint(0,23))
                speed = random.choice([0.0, 55.0, 110.0])
                
                # Run physical Euler simulations
                soc_prof, temp_prof = run_euler_battery_simulation(22.0, speed, random.uniform(40.0, 95.0), 5)
                final_soc = soc_prof[-1]
                peak_temp = max(temp_prof)
                
                active_dtc = None
                # Defect window triggers after 90 days of accumulation
                if has_defect and log_time > (v_info[3] + timedelta(days=90)):
                    peak_temp += random.uniform(28.0, 42.0) # thermodynamic bus cooling failure
                    active_dtc = "P0A7F" if random.random() > 0.4 else "P1A10"
                    
                odometer += (speed * 0.1)
                
                # Check for existing telemetry duplicate to prevent composite unique keys
                telemetry_batch.append((
                    r_vin, log_time.strftime("%Y-%m-%d %H:%M:%S"), round(speed, 1),
                    round(final_soc, 1), round(peak_temp, 1), round(odometer, 1),
                    active_dtc, "DRIVING" if speed > 0 else "CHARGING",
                    37.7749 + random.uniform(-0.15, 0.15), -122.4194 + random.uniform(-0.15, 0.15)
                ))
                
            # OTA updates history
            ota_id = f"OTA-{ota_counter:05d}"
            ota_counter += 1
            db_cursors["connected_vehicle_iot.db"].execute("INSERT INTO connected_over_the_air_updates VALUES (?,?,?,?,?)", (
                ota_id, r_vin, "FIRMWARE_V2.5.4", random.randint(120, 450), "SUCCESS"
            ))
            
            # Driving Profile Analytics
            prof_id = f"PROF-{profile_counter:05d}"
            profile_counter += 1
            db_cursors["connected_vehicle_iot.db"].execute("INSERT INTO connected_driving_profiles VALUES (?,?,?,?,?)", (
                prof_id, r_vin, random.randint(0, 3), random.randint(0, 4), round(random.uniform(15.0, 180.0), 1)
            ))
            
        if telemetry_batch:
            db_cursors["connected_vehicle_iot.db"].executemany("""
            INSERT INTO connected_telemetry (
                vin, timestamp, speed_kmh, battery_soc, cell_temp, odometer, active_dtc, charging_status, latitude, longitude
            ) VALUES (?,?,?,?,?,?,?,?,?,?)
            """, telemetry_batch)
            
        # 8. Service bays, bookings, part requisitions, claims billing, and AI automated claim audits
        db_cursors["connected_vehicle_iot.db"].execute("""
            SELECT DISTINCT vin, active_dtc, odometer, timestamp FROM connected_telemetry 
            WHERE active_dtc IS NOT NULL
        """)
        triggered_alerts = db_cursors["connected_vehicle_iot.db"].fetchall()
        
        for avin, dtc, odo, timestamp_str in triggered_alerts:
            # Check if repair order already exists
            db_cursors["aftersales_warranty.db"].execute(
                "SELECT COUNT(*) FROM aftersales_orders WHERE vin = ?", (avin,)
            )
            if db_cursors["aftersales_warranty.db"].fetchone()[0] > 0:
                continue
                
            service_day = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S") + timedelta(days=random.randint(1, 3))
            wo_id = f"WO-{avin[-6:]}"
            
            replaced_part = "PART-001" if dtc == "P0A7F" else "PART-008"
            complaint = f"Instrument panel thermal warning active. Vehicle limp-mode. Code logged: {dtc}."
            resolution = "Verified battery impedance cooling flow decay. Swapped thermal structural bus module."
            
            # Workshop repair order
            db_cursors["aftersales_warranty.db"].execute("INSERT INTO aftersales_orders VALUES (?,?,?,?,?,?,?,?,?)", (
                wo_id, avin, service_day.strftime("%Y-%m-%d"), round(odo, 1), "Mechanic Austin",
                "DIAGNOSTIC_REPAIR", complaint, resolution, replaced_part
            ))
            
            # Technician Service appointment calendar
            appt_id = f"APT-{appointment_counter:04d}"
            appointment_counter += 1
            db_cursors["aftersales_warranty.db"].execute("INSERT INTO aftersales_appointments VALUES (?,?,?,?,?)", (
                appt_id, "DEAL-001", service_day.strftime("%Y-%m-%d"), random.randint(1, 4), wo_id
            ))
            
            # Garage parts withdrawal
            req_id = f"REQ-{req_counter:04d}"
            req_counter += 1
            db_cursors["aftersales_warranty.db"].execute("INSERT INTO aftersales_parts_requisitions VALUES (?,?,?,?,?)", (
                req_id, wo_id, replaced_part, 1, "FALSE"
            ))
            
            # Submit billing claims
            claim_id = f"CLM-{claim_counter:04d}"
            claim_counter += 1
            parts_cost = 1350.0 if replaced_part == "PART-001" else 420.0
            labor_cost = 240.0
            total_cost = parts_cost + labor_cost
            
            # Verify origin via MES database to determine audit routing (manufacturing traceback)
            db_cursors["manufacturing_mes.db"].execute("SELECT line_id, battery_batch_id FROM mfg_vehicles WHERE vin = ?", (avin,))
            line_id, batt_batch = db_cursors["manufacturing_mes.db"].fetchone()
            
            audit_status = "APPROVED_AUTO"
            prob = 0.05
            decision = "PAYOUT_RELEASED"
            
            # October 2025 Line B Battery Issue
            if line_id == "LINE-B" and batt_batch == "BATT-OCT-25B":
                audit_status = "TRIGGER_AUDIT_MANUFACTURING_DEFECT"
                prob = 0.98
                decision = "AUDIT_REJECTED_RECALL_MAPPED"
                
            db_cursors["aftersales_warranty.db"].execute("INSERT INTO warranty_claims VALUES (?,?,?,?,?,?,?,?)", (
                claim_id, avin, wo_id, dtc, total_cost, parts_cost, labor_cost,
                (service_day + timedelta(days=1)).strftime("%Y-%m-%d")
            ))
            
            # AI claim audit record
            aud_id = f"AUD-{audit_counter:04d}"
            audit_counter += 1
            db_cursors["aftersales_warranty.db"].execute("INSERT INTO warranty_claim_audits VALUES (?,?,?,?,?)", (
                aud_id, claim_id, "MANUFACTURING_FASTENER_TORQUE_DEVIATION", prob, decision
            ))
            
        # 9. Underwritings Contract payment ledger installment streams (sales_finance.db)
        for contract in active_contracts:
            c_id = contract["id"]
            monthly_pmt = contract["payment"]
            orig_date = contract["orig_date"]
            credit_score = contract["credit_score"]
            
            months_passed = (month_date - orig_date).days // 30
            if months_passed <= 0:
                continue
                
            due_day = orig_date + timedelta(days=30 * months_passed)
            p_id = f"PMT-{c_id[-6:]}-{months_passed:02d}"
            
            p_status = "PAID_ON_TIME"
            paid_day_str = due_day.strftime("%Y-%m-%d")
            
            # Solvency risk scenarios
            if credit_score < 630 and random.random() < 0.18:
                p_status = "OVERDUE"
                paid_day_str = None
            elif credit_score < 690 and random.random() < 0.06:
                p_status = "PAID_LATE"
                paid_day_str = (due_day + timedelta(days=random.randint(5, 10))).strftime("%Y-%m-%d")
                
            db_cursors["sales_finance.db"].execute(
                "SELECT COUNT(*) FROM finance_payments WHERE payment_id = ?", (p_id,)
            )
            if db_cursors["sales_finance.db"].fetchone()[0] == 0:
                db_cursors["sales_finance.db"].execute("INSERT INTO finance_payments VALUES (?,?,?,?,?,?)", (
                    p_id, c_id, due_day.strftime("%Y-%m-%d"), paid_day_str, round(monthly_pmt, 2), p_status
                ))
                payment_counter += 1
                
    # Close and save planning Bom system
    conn_planning.commit()
    conn_planning.close()
    
    # Commit and save remaining active systems
    for db_name, conn in db_conns.items():
        conn.commit()
        conn.close()
        print(f"  [COMPLETED] Database persisted: {db_name}")
        
    print("Multi-system synthetic dataset successfully compiled!")

# ==========================================
# 5. MAIN BOOTSTRAP
# ==========================================

if __name__ == "__main__":
    init_all_databases()
    generate_catalogs()
    generate_chronological_data()
    print("All enterprise operational databases successfully populated!")
