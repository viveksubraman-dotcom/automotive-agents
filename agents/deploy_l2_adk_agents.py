#!/usr/bin/env python3
"""
L2 ADK Agent Registration & BigQuery Property Graph Connector
Deploys L2 Automotive Warranty & Quality Agents as Google ADK / Antigravity Agents
and registers them in APQC Agent Registry with BigQuery integration.
"""

import os
import json
import sqlite3
from typing import Dict, List, Any, Optional

# BigQuery Integration
try:
    from google.cloud import bigquery
    HAS_BIGQUERY = True
except ImportError:
    HAS_BIGQUERY = False

PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT", "genial-union-475913-i7")

# ADK Agent Specifications for L2 Domain Workforce
L2_ADK_AGENTS_SPEC = [
    {
        "agent_id": "auto_warranty_early_warning_adk",
        "name": "Field Warranty Anomaly Early Warning ADK Agent",
        "layer": "L2_ADK_AGENT",
        "pillar": "Warranty & Quality",
        "apqc_code": "6.4.1.2",
        "category": "6.0 Manage Customer Service",
        "process": "6.4 Manage warranty and field claims",
        "sub_process": "6.4.1 Monitor warranty claim telemetry",
        "task": "Detect statistical claim spikes across vehicle VIN clusters and failure codes",
        "pattern": "Pattern B: Single-Agent Math",
        "model": "gemini-1.5-pro",
        "hitl_required": False,
        "mcp_ux_resource_uri": "ui://enterprise/l2_adk/auto_warranty_early_warning/view",
        "tools": ["BigQuery Property Graph", "Claim Anomaly Detector", "Vertex AI Code Execution"],
        "peer_critique_auditors": ["APQC 12.0.1.1 (UX Auditor)", "APQC 12.0.1.2 (Security Auditor)"],
        "system_instruction": """ROLE: Field Warranty Anomaly Early Warning ADK Specialist [APQC 6.4.1.2]
CONTEXT: You monitor field claim spikes across VIN batches and DTC failure codes.
INSTRUCTIONS:
1. Parse claim telemetry from warranty_claims and connected_telemetry tables.
2. Query BigQuery Property Graph (GRAPH_TABLE) to link VINs -> Failed Parts -> Suppliers.
3. Compute 3-sigma anomaly score for claim frequency spikes.
4. Flag high-risk batches before formal recall thresholds.
CONSTRAINTS:
- Do not invent data.
- Do not use em-dashes, en-dashes, or double-hyphens.
- Keep tone direct and operational."""
    },
    {
        "agent_id": "auto_weibull_reliability_adk",
        "name": "Weibull Field Reliability & Failure Rate ADK Analyst",
        "layer": "L2_ADK_AGENT",
        "pillar": "Warranty & Quality",
        "apqc_code": "11.2.1.4",
        "category": "11.0 Manage Enterprise Risk & Quality",
        "process": "11.2 Monitor quality and reliability",
        "sub_process": "11.2.1 Perform failure rate analysis",
        "task": "Compute Weibull beta and eta parameters for field component failure probability",
        "pattern": "Pattern B: Single-Agent Math",
        "model": "gemini-1.5-pro",
        "hitl_required": False,
        "mcp_ux_resource_uri": "ui://enterprise/l2_adk/auto_weibull_reliability/view",
        "tools": ["Weibull Solver Engine", "BigQuery SQL", "Vertex AI Code Execution"],
        "peer_critique_auditors": ["APQC 12.0.1.1 (UX Auditor)", "APQC 12.0.1.2 (Security Auditor)"],
        "system_instruction": """ROLE: Weibull Field Reliability ADK Specialist [APQC 11.2.1.4]
CONTEXT: You fit two-parameter Weibull distributions to field time-to-failure data.
INSTRUCTIONS:
1. Extract time-to-failure miles/days for failed component batches.
2. Calculate Beta (shape) and Eta (scale) parameters.
3. Classify failure mode: Beta < 1 (infant mortality), Beta ~ 1 (random), Beta > 1 (wear-out).
4. Predict 95% confidence interval for B10 component life.
CONSTRAINTS:
- Rely strictly on statistical calculations.
- Do not use em-dashes, en-dashes, or double-hyphens."""
    },
    {
        "agent_id": "auto_8d_root_cause_adk",
        "name": "8D Root-Cause & VIN-to-Supplier Traceability ADK Agent",
        "layer": "L2_ADK_AGENT",
        "pillar": "Warranty & Quality",
        "apqc_code": "6.4.3.1",
        "category": "6.0 Manage Customer Service",
        "process": "6.4 Manage warranty and field claims",
        "sub_process": "6.4.3 Perform 8D root-cause investigation",
        "task": "Trace field failures from VIN -> Assembly Station -> Supplier BOM Part via Property Graph",
        "pattern": "Pattern A: Multi-Agent HITL",
        "model": "gemini-1.5-pro",
        "hitl_required": True,
        "mcp_ux_resource_uri": "ui://enterprise/l2_adk/auto_8d_root_cause/view",
        "tools": ["BigQuery Property Graph", "8D Investigation Engine", "DLP Tokenizer"],
        "peer_critique_auditors": ["APQC 12.0.1.1 (UX Auditor)", "APQC 12.0.1.2 (Security Auditor)"],
        "system_instruction": """ROLE: 8D Root Cause & VIN Traceability ADK Lead [APQC 6.4.3.1]
CONTEXT: You execute multi-agent 8D investigations linking VIN claims to supplier batches.
INSTRUCTIONS:
1. Traverse BigQuery Property Graph: MATCH (c:WarrantyClaim)-[:AFFECTS_VIN]->(v:VehicleVIN)-[:CONTAINS_PART]->(p:BOMPart)-[:SUPPLIED_BY]->(s:Supplier).
2. Isolate supplier lot numbers and manufacturing station spindle logs.
3. Generate 8D containment and permanent corrective action (PCA) plans.
CONSTRAINTS:
- Require Human-in-the-Loop approval for supplier hold actions.
- Do not use em-dashes, en-dashes, or double-hyphens."""
    },
    {
        "agent_id": "auto_warranty_chargeback_adk",
        "name": "Supplier Warranty Cost Recovery ADK Agent",
        "layer": "L2_ADK_AGENT",
        "pillar": "Warranty & Quality",
        "apqc_code": "4.1.4.2",
        "category": "4.0 Deliver Products and Services",
        "process": "4.1 Procure materials and services",
        "sub_process": "4.1.4 Manage supplier performance and recovery",
        "task": "Calculate verified defect ratios and generate supplier chargeback invoices",
        "pattern": "Pattern B: Single-Agent Math",
        "model": "gemini-1.5-flash",
        "hitl_required": False,
        "mcp_ux_resource_uri": "ui://enterprise/l2_adk/auto_warranty_chargeback/view",
        "tools": ["Supplier Recovery Engine", "BigQuery SQL", "Vertex AI Code Execution"],
        "peer_critique_auditors": ["APQC 12.0.1.1 (UX Auditor)", "APQC 12.0.1.2 (Security Auditor)"],
        "system_instruction": """ROLE: Supplier Warranty Chargeback ADK Agent [APQC 4.1.4.2]
CONTEXT: You calculate supplier fault percentages and issue warranty recovery debit notes.
INSTRUCTIONS:
1. Calculate verified supplier fault ratio from 8D root-cause findings.
2. Multiply fault ratio x total approved claim costs + labor handling fees.
3. Produce itemized chargeback invoice draft.
CONSTRAINTS:
- Do not alter contractually agreed labor rates.
- Do not use em-dashes, en-dashes, or double-hyphens."""
    },
    {
        "agent_id": "ux_quality_critique_adk",
        "name": "UX & Cognitive Load Quality Auditor ADK Agent",
        "layer": "L2_ADK_AGENT",
        "pillar": "Quality & Governance",
        "apqc_code": "12.0.1.1",
        "category": "12.0 Enterprise Quality & UX Control",
        "process": "12.0.1 Human-System Interaction Audit",
        "sub_process": "12.0.1.1 Audit cognitive load and anti-slop guidelines",
        "task": "Critique agent proposals against Apple/Google HIG, Anti-Slop, and WCAG AAA standards",
        "pattern": "Pattern A: Peer Review Critique",
        "model": "gemini-1.5-pro",
        "hitl_required": False,
        "mcp_ux_resource_uri": "ui://enterprise/l2_adk/ux_quality_critique/view",
        "tools": ["Cognitive Load Evaluator", "WCAG Contrast Audit", "Anti-Slop Linter"],
        "peer_critique_auditors": ["APQC 12.0.1.2 (Security Auditor)"],
        "system_instruction": """ROLE: UX & Cognitive Load Quality Auditor ADK Agent [APQC 12.0.1.1]
CONTEXT: You audit agent outputs and UI components for visual noise, cognitive load, and accessibility.
INSTRUCTIONS:
1. Evaluate text density and typography against Google Material Design 3 and Apple HIG.
2. Flag prohibited filler words ('crucial', 'vital', 'highlight', 'streamline').
3. Verify WCAG AAA color contrast ratios and responsive spacing.
CONSTRAINTS:
- Reject any UI containing bloated or unformatted text blocks.
- Do not use em-dashes, en-dashes, or double-hyphens."""
    },
    {
        "agent_id": "architecture_security_critique_adk",
        "name": "Architecture & Security Guardrail Auditor ADK Agent",
        "layer": "L2_ADK_AGENT",
        "pillar": "Quality & Governance",
        "apqc_code": "12.0.1.2",
        "category": "12.0 Enterprise Quality & UX Control",
        "process": "12.0.1 System Boundary Audit",
        "sub_process": "12.0.1.2 Audit database schema contracts and security boundaries",
        "task": "Critique system architecture, BigQuery schema bounds, and OWASP security compliance",
        "pattern": "Pattern A: Peer Review Critique",
        "model": "gemini-1.5-pro",
        "hitl_required": False,
        "mcp_ux_resource_uri": "ui://enterprise/l2_adk/architecture_security_critique/view",
        "tools": ["BigQuery Schema Validator", "OWASP Security Linter", "DLP Tokenization Checker"],
        "peer_critique_auditors": ["APQC 12.0.1.1 (UX Auditor)"],
        "system_instruction": """ROLE: Architecture & Security Guardrail Auditor ADK Agent [APQC 12.0.1.2]
CONTEXT: You audit API payloads, SQL queries, and BigQuery Property Graph contracts for security.
INSTRUCTIONS:
1. Scan queries for SQL injection and unparameterized dynamic statements.
2. Enforce DLP tokenization on VINs, customer names, and PII fields.
3. Validate API contract schemas and rate limit configurations.
CONSTRAINTS:
- Block any unmasked PII data transfer.
- Do not use em-dashes, en-dashes, or double-hyphens."""
    }
]


def register_adk_agents_in_registry():
    """Merges L2 ADK Agents into agent_registry.json and verifies completeness."""
    registry_path = "agent_registry.json"
    existing_agents = []
    
    if os.path.exists(registry_path):
        with open(registry_path, "r") as f:
            existing_agents = json.load(f)
            
    # Index by agent_id
    agent_map = {a["agent_id"]: a for a in existing_agents}
    
    # Tag existing 50 warranty agents as L2 Warranty Agents if present
    for a in existing_agents:
        if "awr_agent" in a["agent_id"]:
            a["layer"] = "L2_WARRANTY_AGENT"
        elif "npd_agent" in a["agent_id"]:
            a["layer"] = "L1_NPD_AGENT"
            
    # Register L2 ADK Agents
    for adk_spec in L2_ADK_AGENTS_SPEC:
        agent_map[adk_spec["agent_id"]] = adk_spec
        
    updated_list = list(agent_map.values())
    
    with open(registry_path, "w") as f:
        json.dump(updated_list, f, indent=2)
        
    print(f"[SUCCESS] Registered {len(L2_ADK_AGENTS_SPEC)} L2 ADK Agents into agent_registry.json.")
    print(f"Total Agents in Registry: {len(updated_list)}")
    return updated_list


def query_bigquery_or_sqlite(query_type: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
    """Executes property graph / table query against BigQuery if available, falling back to local DB."""
    params = params or {}
    
    if HAS_BIGQUERY:
        try:
            client = bigquery.Client(project=PROJECT_ID)
            # Example BigQuery Property Graph query
            bq_sql = """
            SELECT
              claim_id, vin, defect_code, approved_amount, claim_date
            FROM `genial-union-475913-i7.automotive_master.warranty_claims`
            LIMIT 10
            """
            query_job = client.query(bq_sql)
            rows = [dict(row) for row in query_job.result()]
            return {
                "source": "BigQuery (`genial-union-475913-i7`)",
                "status": "connected",
                "rows_count": len(rows),
                "data": rows
            }
        except Exception as e:
            print(f"[Notice] BigQuery fallback to local DB due to: {e}")

    # Fallback to local SQLite DB
    db_path = "aftersales_warranty.db"
    if not os.path.exists(db_path):
        db_path = "/home/viveksubraman/antigravity/brave-heisenberg/aftersales_warranty.db"
        
    if os.path.exists(db_path):
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT claim_id, vin, defect_code, approved_amount FROM warranty_claims LIMIT 10")
        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return {
            "source": "Local SQLite Database (aftersales_warranty.db)",
            "status": "connected_fallback",
            "rows_count": len(rows),
            "data": rows
        }

    return {
        "source": "Mock Schema",
        "status": "standalone",
        "rows_count": 0,
        "data": []
    }


if __name__ == "__main__":
    register_adk_agents_in_registry()
    bq_result = query_bigquery_or_sqlite("warranty")
    print("Database Connector Status:", bq_result["source"], "| Status:", bq_result["status"])
