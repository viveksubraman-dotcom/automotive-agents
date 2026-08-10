#!/usr/bin/env python3
"""
deploy_108_individual_agents.py

Deploys 108 separate Cloud Run microservice services concurrently using the
pre-built image in Artifact Registry.
Maps each agent ID to its dedicated Cloud Run service URL.
Generates updated A2A Cards and syncs with Vertex AI Agent Registry.
"""

import os
import sys
import json
import subprocess
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

PROJECT_ID = "genial-union-475913-i7"
REGION = "us-central1"
IMAGE_TAG = f"us-central1-docker.pkg.dev/{PROJECT_ID}/cloud-run-source-deploy/agent-microservice:latest"

try:
    from app import EMBEDDED_AGENT_REGISTRY
except ImportError:
    print("[ERROR] Could not import EMBEDDED_AGENT_REGISTRY from app.py")
    sys.exit(1)

def get_access_token():
    try:
        return subprocess.check_output(["gcloud", "auth", "print-access-token"]).decode().strip()
    except Exception as e:
        print(f"[ERROR] Failed to get gcloud access token: {e}")
        sys.exit(1)

def sanitize_service_name(agent_id):
    s = str(agent_id).replace("_", "-").lower()
    if not s.startswith("agent-"):
        s = "agent-" + s
    if len(s) > 63:
        s = s[:63].rstrip("-")
    return s

def deploy_single_agent_service(agent):
    agent_id = agent.get("agent_id") or agent.get("id")
    service_name = sanitize_service_name(agent_id)
    
    cmd = [
        "gcloud", "run", "deploy", service_name,
        "--image", IMAGE_TAG,
        "--region", REGION,
        "--platform", "managed",
        "--allow-unauthenticated",
        "--set-env-vars", f"AGENT_ID={agent_id}",
        "--format", "value(status.url)",
        "--quiet"
    ]
    
    try:
        url = subprocess.check_output(cmd, stderr=subprocess.STDOUT).decode().strip()
        return (agent_id, service_name, True, url, "Success")
    except subprocess.CalledProcessError as e:
        err_msg = e.output.decode("utf-8", errors="ignore")
        return (agent_id, service_name, False, None, err_msg[:200])

def main():
    print(f"Loaded {len(EMBEDDED_AGENT_REGISTRY)} agents to deploy as individual Cloud Run microservices.")
    print(f"Using Container Image: {IMAGE_TAG}")

    print("\n========================================================")
    print(f" Deploying {len(EMBEDDED_AGENT_REGISTRY)} Individual Cloud Run Services...")
    print("========================================================")

    results = []
    success_count = 0
    fail_count = 0
    deployed_urls = {}

    with ThreadPoolExecutor(max_workers=20) as executor:
        futures = [executor.submit(deploy_single_agent_service, agent) for agent in EMBEDDED_AGENT_REGISTRY]
        for future in as_completed(futures):
            agent_id, service_name, success, url, msg = future.result()
            if success:
                success_count += 1
                deployed_urls[agent_id] = url
                print(f"[+] Deployed {service_name} -> {url}")
            else:
                fail_count += 1
                print(f"[-] Failed {service_name}: {msg}")

    print("\n========================================================")
    print(f" DEPLOYMENT SUMMARY: {success_count} succeeded, {fail_count} failed.")
    print("========================================================")

    # Export A2A Agent Cards with dedicated URLs
    a2a_cards = []
    for agent in EMBEDDED_AGENT_REGISTRY:
        agent_id = agent.get("agent_id")
        name = agent.get("name", agent_id)
        url = deployed_urls.get(agent_id, f"https://autometric-workforce-297934069315.us-central1.run.app/api/agents/{agent_id}")
        
        a2a_cards.append({
            "name": name,
            "id": agent_id,
            "service_url": url,
            "description": f"APQC {agent.get('apqc_code', '')}: {name}",
            "protocolVersion": "1.0",
            "url": f"{url}/api/query",
            "skills": [agent.get("apqc_code", ""), agent.get("pillar", "")],
            "metadata": {
                "runtime": "Individual Cloud Run Microservice",
                "apqc_code": agent.get("apqc_code"),
                "bigquery_graph": agent.get("bigquery_graph_name")
            }
        })

    with open("a2a_individual_agent_services.json", "w") as f:
        json.dump({"agents": a2a_cards}, f, indent=2)
    print(f"[+] Saved individual service URLs to 'a2a_individual_agent_services.json'.")

if __name__ == "__main__":
    main()
