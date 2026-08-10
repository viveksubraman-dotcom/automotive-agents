#!/usr/bin/env python3
"""
Automotive Industry Agentic Universe Engine (APQC 2.0, 4.0, 6.0, 11.0)
Specialized analytics for New Product Introduction (NPI) & After-Sales Warranty / Quality.
"""

import json
import math
import argparse
from typing import Dict, List

class AutomotiveAgenticEngine:
    def __init__(self):
        self.version = "2026.1"
        self.sector = "Automotive & Mobility"

    def calculate_bom_target_cost_variance(self, target_cost: float, actual_cost: float, trim_level: str) -> Dict:
        """APQC 2.1.2.3: Calculate BOM target vs actual cost variance across vehicle trims."""
        variance = actual_cost - target_cost
        pct_variance = (variance / target_cost) * 100
        status = "CRITICAL_OVER_BUDGET" if pct_variance > 5.0 else ("WARNING_OVER_BUDGET" if pct_variance > 0 else "ON_TARGET")
        
        return {
            "trim_level": trim_level,
            "target_cost_usd": target_cost,
            "actual_cost_usd": actual_cost,
            "variance_usd": round(variance, 2),
            "percentage_variance": round(pct_variance, 2),
            "status": status,
            "apqc_code": "2.1.2.3"
        }

    def calculate_rpn_dfmea_gate(self, severity: int, occurrence: int, detection: int) -> Dict:
        """APQC 2.1.4.1: Compute DFMEA Risk Priority Number (RPN) and launch gate status."""
        rpn = severity * occurrence * detection
        hitl_hold = True if (rpn > 120 or severity >= 8) else False
        gate_status = "HOLD_LAUNCH_GATE" if hitl_hold else "APPROVED_FOR_BUILD"

        return {
            "severity": severity,
            "occurrence": occurrence,
            "detection": detection,
            "rpn_score": rpn,
            "hitl_hold_required": hitl_hold,
            "gate_status": gate_status,
            "apqc_code": "2.1.4.1"
        }

    def calculate_weibull_reliability(self, beta: float, eta: float, time_months: float) -> Dict:
        """APQC 11.2.1.4: Compute Weibull Reliability R(t) and failure probability F(t)."""
        # R(t) = exp(-(t/eta)^beta)
        reliability = math.exp(-1.0 * math.pow(time_months / eta, beta))
        failure_prob = 1.0 - reliability

        if beta < 1.0:
            failure_mode = "Infant Mortality (Manufacturing / Assembly Defect)"
        elif 0.95 <= beta <= 1.05:
            failure_mode = "Random Constant Failure Rate"
        else:
            failure_mode = "Wear-Out Degradation (End-of-Life Material Fatigue)"

        return {
            "beta_shape_parameter": beta,
            "eta_scale_months": eta,
            "operational_time_months": time_months,
            "reliability_pct": round(reliability * 100, 2),
            "unreliability_failure_prob_pct": round(failure_prob * 100, 2),
            "diagnosed_failure_mode": failure_mode,
            "apqc_code": "11.2.1.4"
        }

    def calculate_supplier_warranty_recovery(self, claims: List[Dict]) -> Dict:
        """APQC 4.1.4.2: Calculate verified supplier defect ratio and warranty chargeback recovery."""
        total_claims_cost = sum(c["claim_cost"] for c in claims)
        verified_supplier_cost = sum(c["claim_cost"] for c in claims if c.get("supplier_fault", False))
        recovery_ratio = (verified_supplier_cost / total_claims_cost) if total_claims_cost > 0 else 0.0

        return {
            "total_field_claims_count": len(claims),
            "total_warranty_cost_usd": round(total_claims_cost, 2),
            "verified_supplier_fault_cost_usd": round(verified_supplier_cost, 2),
            "chargeback_recovery_ratio_pct": round(recovery_ratio * 100, 2),
            "chargeback_invoice_status": "CHARGEBACK_ISSUED" if verified_supplier_cost > 0 else "NO_RECOVERY",
            "apqc_code": "4.1.4.2"
        }

    def simulate_automotive_universe(self) -> Dict:
        """Simulates full NPI + After-Sales Warranty Closed-Loop Execution."""
        # 1. NPI BOM Target Cost
        cost_eval = self.calculate_bom_target_cost_variance(18500.00, 19420.00, "EV Platinum Trim")

        # 2. DFMEA Gate Evaluation
        dfmea_eval = self.calculate_rpn_dfmea_gate(8, 4, 4) # Severity 8 => RPN 128 => HOLD

        # 3. Field Weibull Reliability
        weibull_eval = self.calculate_weibull_reliability(0.75, 36.0, 12.0) # Infant mortality

        # 4. Supplier Warranty Recovery
        claims = [
            {"vin": "1G1Y72D40R510001", "claim_cost": 1250.00, "supplier_fault": True, "part": "Hydraulic Valve #3"},
            {"vin": "1G1Y72D40R510002", "claim_cost": 1400.00, "supplier_fault": True, "part": "Hydraulic Valve #3"},
            {"vin": "1G1Y72D40R510003", "claim_cost": 850.00, "supplier_fault": False, "part": "Wiring Harness"}
        ]
        recovery_eval = self.calculate_supplier_warranty_recovery(claims)

        # 5. Closed-Loop Feedback
        closed_loop_action = {
            "trigger": "Field Warranty Weibull Beta < 1.0 (Infant Mortality) + Supplier Chargeback Issued",
            "closed_loop_target": "NPI Engineering Change Order (ECO-2026-884)",
            "action": "Revise Hydraulic Valve #3 Seal Specification in DFMEA (RPN reduction from 128 -> 32)",
            "status": "ECO_INJECTED_INTO_NEXT_GEN_PLATFORM"
        }

        return {
            "industry": "Automotive & Mobility",
            "npd_target_cost_analysis": cost_eval,
            "npd_dfmea_gate_analysis": dfmea_eval,
            "aftersales_weibull_analysis": weibull_eval,
            "supplier_warranty_recovery": recovery_eval,
            "closed_loop_npi_feedback": closed_loop_action
        }

def main():
    parser = argparse.ArgumentParser(description="Automotive Agentic Universe Simulation CLI")
    parser.add_argument("--simulate", action="store_true", help="Run full Automotive NPI + Warranty simulation")
    args = parser.parse_args()

    engine = AutomotiveAgenticEngine()
    res = engine.simulate_automotive_universe()
    print(json.dumps(res, indent=2))

if __name__ == "__main__":
    main()
