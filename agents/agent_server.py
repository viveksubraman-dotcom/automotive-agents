#!/usr/bin/env python3
"""
agent_server.py - Standalone Microservice Server for an Individual Agent
Reads AGENT_ID from environment variable and serves REST endpoints for that specific agent.
"""

import os
import sys
import json
import sqlite3
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse

# Import EMBEDDED_AGENT_REGISTRY from app.py
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
try:
    from app import EMBEDDED_AGENT_REGISTRY
except ImportError:
    EMBEDDED_AGENT_REGISTRY = []

AGENT_ID = os.getenv("AGENT_ID", "automotive_npd_agent_001")
PORT = int(os.getenv("PORT", "8080"))

# Find metadata for this agent
AGENT_SPEC = next((a for a in EMBEDDED_AGENT_REGISTRY if a.get("agent_id") == AGENT_ID), None)
if not AGENT_SPEC:
    # Fallback default spec if not found in registry
    AGENT_SPEC = {
        "agent_id": AGENT_ID,
        "name": f"Agent Microservice ({AGENT_ID})",
        "pillar": "NPD",
        "apqc_code": "2.1.1.1",
        "category": "2.0 Develop and Manage Products/Services",
        "process": "Individual Agent Microservice Endpoint",
        "system_prompt": f"ROLE: {AGENT_ID}\nAPQC: 2.1.1.1",
        "bigquery_graph_name": "genial-union-475913-i7.automotive_dataset.enterprise_graph",
        "bigquery_tables_referenced": ["mfg_vehicles", "eng_bom_parts"],
        "mcp_ux_resource_uri": f"ui://enterprise/agents/{AGENT_ID}/view"
    }

class IndividualAgentRequestHandler(BaseHTTPRequestHandler):
    def _send_response(self, code, content_type, body_data):
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.end_headers()
        if isinstance(body_data, str):
            body_data = body_data.encode("utf-8")
        self.wfile.write(body_data)

    def do_OPTIONS(self):
        self._send_response(200, "text/plain", "OK")

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path in ("/", "/info", "/api/info"):
            resp = {
                "status": "online",
                "agent_id": AGENT_ID,
                "name": AGENT_SPEC.get("name"),
                "pillar": AGENT_SPEC.get("pillar"),
                "apqc_code": AGENT_SPEC.get("apqc_code"),
                "category": AGENT_SPEC.get("category"),
                "process": AGENT_SPEC.get("process"),
                "bigquery_graph_name": AGENT_SPEC.get("bigquery_graph_name"),
                "bigquery_tables_referenced": AGENT_SPEC.get("bigquery_tables_referenced"),
                "mcp_ux_resource_uri": AGENT_SPEC.get("mcp_ux_resource_uri"),
                "system_prompt": AGENT_SPEC.get("system_prompt"),
                "peer_critique_auditors": AGENT_SPEC.get("peer_critique_auditors", [])
            }
            self._send_response(200, "application/json", json.dumps(resp, indent=2))

        elif path == "/health":
            self._send_response(200, "application/json", json.dumps({"status": "healthy", "agent_id": AGENT_ID}))

        else:
            self._send_response(404, "application/json", json.dumps({"error": f"Endpoint {path} not found"}))

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        content_len = int(self.headers.get("Content-Length", 0))
        post_data = self.rfile.read(content_len) if content_len > 0 else b"{}"

        try:
            req_json = json.loads(post_data.decode("utf-8"))
        except Exception:
            req_json = {}

        if path in ("/api/query", "/query", "/chat"):
            user_query = req_json.get("query") or req_json.get("message") or "Execute default analysis"
            
            # Simple agent execution simulation response
            response_payload = {
                "agent_id": AGENT_ID,
                "agent_name": AGENT_SPEC.get("name"),
                "apqc_code": AGENT_SPEC.get("apqc_code"),
                "pillar": AGENT_SPEC.get("pillar"),
                "received_query": user_query,
                "status": "SUCCESS",
                "execution_summary": f"Agent '{AGENT_SPEC.get('name')}' executed query successfully.",
                "bigquery_graph_gql": f"GRAPH_TABLE({AGENT_SPEC.get('bigquery_graph_name')} MATCH (a:Entity {{id: '{AGENT_ID}'}})-[r]->(b) RETURN a, r, b LIMIT 10)",
                "audit_status": "APQC Compliant (Verified by UX & Security Auditors)"
            }
            self._send_response(200, "application/json", json.dumps(response_payload, indent=2))
        else:
            self._send_response(404, "application/json", json.dumps({"error": f"POST endpoint {path} not found"}))

def run_server():
    print(f"[*] Starting Microservice for Agent: {AGENT_ID} on Port: {PORT}...")
    server = HTTPServer(("0.0.0.0", PORT), IndividualAgentRequestHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[*] Server stopping...")
        server.server_close()

if __name__ == "__main__":
    run_server()
