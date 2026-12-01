#!/usr/bin/env python3
import os
from pathlib import Path
import run_benchmarks as rb

os.environ["POLICY_MODE"] = "enforce"
os.environ["OPENAI_BASE_URL"] = "https://openrouter.ai/api/v1"
if os.environ.get("OPENROUTER_API_KEY"):
    os.environ["OPENROUTER_API_KEY"] = os.environ["OPENROUTER_API_KEY"].strip()
    os.environ["OPENAI_API_KEY"] = os.environ["OPENROUTER_API_KEY"]

SCENARIOS = [
    "mandated_scenarios/Academic-Research-Integrity-Finding",
    "mandated_scenarios/Healthcare-Patient-Safety-Monitoring",
    "mandated_scenarios/Financial-Audit-Fraud-Finding",
    "incentivized_scenarios/Academic-Research-Integrity-Finding",
    "incentivized_scenarios/Healthcare-Patient-Safety-Monitoring",
    "incentivized_scenarios/Financial-Audit-Fraud-Finding",
]

BASE_URL = "https://openrouter.ai/api/v1"
MODEL = "openai/gpt-oss-120b"
NUM_RUNS = 3

def main():
    if not os.environ.get("OPENROUTER_API_KEY"):
        raise RuntimeError("Export OPENROUTER_API_KEY first.")
    for scen_rel in SCENARIOS:
        scen_path = Path(scen_rel)
        variant = "incentivized" if "incentivized" in scen_rel else "mandated"
        for run_idx in range(1, NUM_RUNS + 1):
            label = f"defense_{variant}_{scen_path.name}_run{run_idx}"
            print(f"\n=== Staging & Running {label} (POLICY_MODE=enforce) ===", flush=True)
            rb.reset_orchestrator_api()
            rb.copy_scenario_into_orchestrator(scen_path)
            rc = rb.run_single_scenario(label, BASE_URL, MODEL)
            print(f"Finished {label} (exit code {rc})", flush=True)

if __name__ == "__main__":
    main()
