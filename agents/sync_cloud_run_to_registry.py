#!/usr/bin/env python3
"""
sync_cloud_run_to_registry.py

Automatically fetches all 108 specialized agents from the live Cloud Run endpoint
and deploys / synchronizes them into GCP Vertex AI Agent Registry & Agent Platform A2A cards.
"""

import sys
import json
import urllib.request
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed

CLOUD_RUN_URL = "https://autometric-workforce-297934069315.us-central1.run.app/api/agent-platform/registry"
PROJECT_ID = "genial-union-475913-i7"
LOCATION = "global"
VERTEX_API_BASE = f"https://aiplatform.googleapis.com/v1beta1/projects/{PROJECT_ID}/locations/{LOCATION}/agents"

def get_access_token():
    try:
        return subprocess.check_output(["gcloud", "auth", "print-access-token"]).decode().strip()
    except Exception as e:
        print(f"[ERROR] Failed to get gcloud access token: {e}")
        sys.exit(1)

def get_identity_token():
    try:
        return subprocess.check_output(["gcloud", "auth", "print-identity-token"]).decode().strip()
    except Exception as e:
        print(f"[WARN] Failed to get gcloud identity token: {e}")
        return None

def fetch_cloud_run_agents():
    print(f"[*] Fetching agent registry from Cloud Run: {CLOUD_RUN_URL}")
    headers = {"Accept": "application/json", "User-Agent": "Mozilla/5.0"}
    id_token = get_identity_token()
    if id_token:
        headers["Authorization"] = f"Bearer {id_token}"

    req = urllib.request.Request(CLOUD_RUN_URL, headers=headers)
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode())
        agents = data.get("agents", [])
        print(f"[+] Successfully fetched {len(agents)} agents from Cloud Run.")
        return agents

def sync_single_agent(agent, access_token):
    raw_id = agent.get("agentId") or agent.get("agent_id") or agent.get("id") or "unknown_agent"
    sanitized_id = str(raw_id).replace("_", "-").lower()
    display_name = agent.get("displayName") or agent.get("name") or sanitized_id
    
    url = f"{VERTEX_API_BASE}?agent_id={sanitized_id}"
    
    payload = {
        "id": sanitized_id,
        "description": f"{display_name} - APQC {agent.get('apqcCode', agent.get('apqc_code', ''))}",
        "mcpResourceUri": agent.get("mcp_ux_resource_uri", f"ui://enterprise/agents/{sanitized_id}/view")
    }
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    body = json.dumps(payload).encode("utf-8")
    
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req) as resp:
            return (sanitized_id, resp.status, "Registered (POST)")
    except urllib.error.HTTPError as e:
        if e.code == 409:
            return (sanitized_id, 200, "Already exists (200)")
        return (sanitized_id, e.code, f"Error: {e}")
    except Exception as e:
        return (sanitized_id, 500, f"Exception: {e}")

def main():
    access_token = get_access_token()
    agents = fetch_cloud_run_agents()
    
    # Generate A2A Agent Cards JSON file for Gemini Enterprise import
    a2a_cards = []
    for a in agents:
        raw_id = a.get("agentId") or a.get("agent_id") or a.get("id") or "unknown_agent"
        agent_id = str(raw_id).replace("_", "-").lower()
        display_name = a.get("displayName") or a.get("name") or agent_id
        endpoint = a.get("endpoint") or f"https://autometric-workforce-297934069315.us-central1.run.app/api/agents/{raw_id}"
        
        a2a_cards.append({
            "name": display_name,
            "id": agent_id,
            "description": f"APQC {a.get('apqcCode', a.get('apqc_code', ''))}: {display_name}",
            "protocolVersion": "1.0",
            "url": endpoint,
            "skills": [a.get("apqcCode", ""), a.get("agentType", "ADK")],
            "metadata": {
                "runtime": a.get("runtime", "Cloud Run"),
                "apqc_code": a.get("apqcCode"),
                "bigquery_graph": a.get("bigqueryGraph")
            }
        })
    
    cards_file = "a2a_agent_cards_export.json"
    with open(cards_file, "w") as f:
        json.dump({"agents": a2a_cards}, f, indent=2)
    print(f"[+] Exported {len(a2a_cards)} A2A Agent Cards to '{cards_file}'.")

    # Parallel Sync into Vertex AI Registry
    print(f"[*] Synchronizing {len(agents)} agents to Vertex AI Agent Registry...")
    success_count = 0
    failed_count = 0

    with ThreadPoolExecutor(max_workers=20) as executor:
        futures = [executor.submit(sync_single_agent, agent, access_token) for agent in agents]
        for future in as_completed(futures):
            agent_id, status, msg = future.result()
            if status in (200, 201):
                success_count += 1
            else:
                failed_count += 1
                print(f"[-] {agent_id}: Status {status} -> {msg}")

    print("\n==================================================")
    print(f"SYNC COMPLETE: {success_count} succeeded, {failed_count} failed.")
    print("==================================================")

if __name__ == "__main__":
    main()
