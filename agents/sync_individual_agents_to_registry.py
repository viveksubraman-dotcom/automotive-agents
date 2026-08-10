#!/usr/bin/env python3
"""
sync_individual_agents_to_registry.py

Synchronizes all 108 individual Cloud Run agent microservices into GCP Vertex AI Agent Registry.
Uses the correct GoogleCloudAiplatformV1beta1Agent API schema.
"""

import sys
import json
import subprocess
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

PROJECT_ID = "genial-union-475913-i7"
LOCATION = "global"
VERTEX_API_BASE = f"https://aiplatform.googleapis.com/v1beta1/projects/{PROJECT_ID}/locations/{LOCATION}/agents"

def get_access_token():
    try:
        return subprocess.check_output(["gcloud", "auth", "print-access-token"]).decode().strip()
    except Exception as e:
        print(f"[ERROR] Failed to get gcloud access token: {e}")
        sys.exit(1)

def sync_single_agent(agent_card, access_token):
    raw_id = agent_card.get("id") or "unknown_agent"
    sanitized_id = f"agent-{str(raw_id).replace('_', '-').lower()}"
    display_name = agent_card.get("name") or sanitized_id
    service_url = agent_card.get("service_url") or ""
    apqc_code = agent_card.get("apqc_code") or ""
    pillar = agent_card.get("pillar") or ""
    description = agent_card.get("description") or display_name
    
    url = VERTEX_API_BASE
    
    payload = {
        "id": sanitized_id,
        "description": description,
        "base_agent": "antigravity-preview-05-2026",
        "system_instruction": f"You are {display_name} specializing in APQC {apqc_code} for pillar {pillar}.",
        "metadata": {
            "endpoint": service_url,
            "apqc_code": apqc_code,
            "pillar": pillar,
            "display_name": display_name
        }
    }
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    body = json.dumps(payload).encode("utf-8")
    
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req) as resp:
            return (sanitized_id, resp.status, "Registered (200/201)")
    except urllib.error.HTTPError as e:
        if e.code in (409, 400) and "already exists" in e.read().decode().lower():
            return (sanitized_id, 200, "Already registered")
        return (sanitized_id, e.code, f"Error: {e}")
    except Exception as e:
        return (sanitized_id, 500, f"Exception: {e}")

def main():
    access_token = get_access_token()
    
    with open("a2a_individual_agent_services.json", "r") as f:
        data = json.load(f)
    
    agents = data.get("agents", [])
    print(f"[*] Registering {len(agents)} individual Cloud Run agent microservices in Vertex AI Agent Registry...")

    success_count = 0
    failed_count = 0

    with ThreadPoolExecutor(max_workers=15) as executor:
        futures = [executor.submit(sync_single_agent, agent, access_token) for agent in agents]
        for future in as_completed(futures):
            agent_id, status, msg = future.result()
            if status in (200, 201):
                success_count += 1
            else:
                failed_count += 1
                print(f"[-] {agent_id}: Status {status} -> {msg}")

    print("\n==================================================")
    print(f"VERTEX AI AGENT REGISTRY REGISTRATION COMPLETE: {success_count} registered successfully, {failed_count} failed.")
    print("==================================================")

if __name__ == "__main__":
    main()
