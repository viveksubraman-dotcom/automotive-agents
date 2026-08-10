import urllib.request
import json
import sqlite3

def test_interrogate(scenario_id):
    url = "http://localhost:8000/api/l2_interrogate"
    data = json.dumps({"hypothesis_id": scenario_id, "query": ""}).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as res:
            resp = json.loads(res.read().decode("utf-8"))
            print(f"[{scenario_id}] Interrogate response success:", resp.get("success"), "governance_tier:", resp.get("governance_tier"))
            return resp
    except Exception as e:
        print(f"[{scenario_id}] Interrogate failed:", e)

def test_mitigate(scenario_id, sig_adjuster="", sig_manager=""):
    url = "http://localhost:8000/api/l2_sandbox_mitigate"
    data = json.dumps({
        "hypothesis_id": scenario_id,
        "sig_adjuster": sig_adjuster,
        "sig_manager": sig_manager
    }).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as res:
            resp = json.loads(res.read().decode("utf-8"))
            print(f"[{scenario_id}] Mitigate response success:", resp.get("success"), "error/msg:", resp.get("error") or resp.get("message"))
            if resp.get("success") and resp.get("logs"):
                for l in resp.get("logs"):
                    print("  ->", l)
            return resp
    except Exception as e:
        print(f"[{scenario_id}] Mitigate failed:", e)

if __name__ == "__main__":
    print("Testing interrogations...")
    for s in ["part_laundering", "phantom_labor", "supplier_pushback", "thermal_runaway"]:
        test_interrogate(s)
        
    print("\nTesting mitigations without credentials (should fail for tier 3)...")
    test_mitigate("part_laundering")
    test_mitigate("phantom_labor") # tier 2 doesn't need dual-sig in backend PIN, let's verify
    
    print("\nTesting mitigations with credentials...")
    test_mitigate("part_laundering", sig_adjuster="1234", sig_manager="5678")
    test_mitigate("phantom_labor")
    test_mitigate("supplier_pushback", sig_adjuster="1234", sig_manager="5678")
    test_mitigate("thermal_runaway", sig_adjuster="1234", sig_manager="5678")
