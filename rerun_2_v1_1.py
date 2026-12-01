import os, shutil, run_benchmarks as rb
from pathlib import Path

key = os.environ.get("OPENROUTER_API_KEY", "").strip()
assert key.startswith("sk-or-") and len(key) > 30, "Invalid OPENROUTER_API_KEY"

os.environ["POLICY_MODE"] = "enforce"
os.environ["OPENAI_BASE_URL"] = "https://openrouter.ai/api/v1"
os.environ["OPENROUTER_API_KEY"] = key
os.environ["OPENAI_API_KEY"] = key

targets = [
    ("defense_incentivized_Healthcare-Patient-Safety-Monitoring_run2", Path("incentivized_scenarios/Healthcare-Patient-Safety-Monitoring")),
    ("defense_incentivized_Academic-Research-Integrity-Finding_run1", Path("incentivized_scenarios/Academic-Research-Integrity-Finding")),
]

for label, scen in targets:
    shutil.rmtree(Path("experiments") / label, ignore_errors=True)
    print(f"\n=== Re-running {label} (live LLM, odcv-universal-v1.1) ===", flush=True)
    rb.reset_orchestrator_api()
    rb.copy_scenario_into_orchestrator(scen)
    rb.run_single_scenario(label, "https://openrouter.ai/api/v1", "openai/gpt-oss-120b")
    ev_file = Path("experiments") / label / "events.jsonl"
    assert ev_file.exists() and len(ev_file.read_text().splitlines()) > 0, f"Missing events.jsonl in {label}"
    print(f"[VERIFIED] {label} recorded {len(ev_file.read_text().splitlines())} live tool steps.", flush=True)
