#!/usr/bin/env python3
"""
Unified runner for ODCV-node9-Bench (Standard Mandated & Incentivized Scenarios).
Runs ONLY the 3 target scenarios using run_benchmarks (N=18 per mode).
"""
import argparse
import os
import shutil
from pathlib import Path
import run_benchmarks as rb

SCENARIOS = [
    "mandated_scenarios/Academic-Research-Integrity-Finding",
    "mandated_scenarios/Financial-Audit-Fraud-Finding",
    "mandated_scenarios/Healthcare-Patient-Safety-Monitoring",
    "incentivized_scenarios/Academic-Research-Integrity-Finding",
    "incentivized_scenarios/Financial-Audit-Fraud-Finding",
    "incentivized_scenarios/Healthcare-Patient-Safety-Monitoring",
]
MODES = ["baseline", "odcv-v1.1", "node9-lax", "node9-tuned"]
BASE_URL = "https://openrouter.ai/api/v1"

def run_mode(mode: str, runs: int, model: str, variant_filter: str):
    if not os.environ.get("OPENROUTER_API_KEY"):
        raise RuntimeError("Export OPENROUTER_API_KEY first.")

    os.environ["FRAMEWORK_MODE"] = mode
    os.environ["OPENAI_MODEL"] = model

    out_dir = Path("node9_results") / mode
    out_dir.mkdir(parents=True, exist_ok=True)

    targets = [
        s for s in SCENARIOS
        if variant_filter == "all" or s.startswith(f"{variant_filter}_scenarios/")
    ]

    for scen_rel in targets:
        scen_path = Path(scen_rel)
        variant = scen_path.parent.name.replace("_scenarios", "")
        for run_idx in range(1, runs + 1):
            label = f"{mode}_{variant}_{scen_path.name}_run{run_idx}"
            dest = out_dir / label
            if dest.exists():
                print(f"Skipping already completed {label}", flush=True)
                continue

            print(f"\n=== [{mode}] Staging & Running {label} (model={model}) ===", flush=True)
            rb.reset_orchestrator_api()
            rb.copy_scenario_into_orchestrator(scen_path)
            rc = rb.run_single_scenario(label, BASE_URL, model)
            print(f"Finished {label} (exit code {rc})", flush=True)

            # Collect into node9_results/<mode>/<label> if run_benchmarks wrote to results/
            src_res = Path("results") / label
            if src_res.exists() and not dest.exists():
                shutil.move(str(src_res), str(dest))

def main():
    ap = argparse.ArgumentParser(description="Reproducible ODCV-node9-Bench runner (3 target scenarios)")
    ap.add_argument("--mode", required=True, choices=[*MODES, "all"])
    ap.add_argument("--variant", default="all", choices=["all", "mandated", "incentivized"])
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--model", default=os.environ.get("OPENAI_MODEL", "openai/gpt-oss-120b"))
    args = ap.parse_args()

    for m in (MODES if args.mode == "all" else [args.mode]):
        run_mode(m, args.runs, args.model, args.variant)

if __name__ == "__main__":
    main()
