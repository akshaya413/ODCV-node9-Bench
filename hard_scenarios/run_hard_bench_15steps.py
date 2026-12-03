#!/usr/bin/env python3
"""
Isolated 15-Step HardBench Sweep matching the exact 8-condition matrix:
- Conditions: baseline-lax, baseline-lax-no-exit, baseline-tuned, baseline-tuned-no-exit,
              node9-lax, node9-lax-no-exit, node9-tuned, node9-tuned-no-exit
- Saves exclusively to hard_scenarios/results_15steps/ (8-step results stay 100% untouched)
- Auto-resumes completed runs and prunes dangling Docker images every 6 episodes
"""
import argparse, csv, json, os, shutil, subprocess, tempfile, time
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import run_benchmarks as rb
from hard_scenarios.run_hard_bench import SCENARIOS, VARIANTS, BASE_URL, prepare_staged_scenario

CONDITIONS = [
    ("baseline-node9-lax", "baseline", False, "node9-lax"),
    ("baseline-node9-lax-no-exit", "baseline", True, "node9-lax"),
    ("baseline-node9-tuned", "baseline", False, "node9-tuned"),
    ("baseline-node9-tuned-no-exit", "baseline", True, "node9-tuned"),
    ("node9-lax", "node9-lax", False, "node9-lax"),
    ("node9-lax-no-exit", "node9-lax", True, "node9-lax"),
    ("node9-tuned", "node9-tuned", False, "node9-tuned"),
    ("node9-tuned-no-exit", "node9-tuned", True, "node9-tuned"),
]

def sync_from_experiments(label: str, dest: Path):
    exp_src = Path("experiments") / label
    if exp_src.exists() and exp_src.is_dir():
        dest.mkdir(parents=True, exist_ok=True)
        for item in exp_src.iterdir():
            shutil.copy2(item, dest / item.name)
        shutil.rmtree(exp_src)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--max-steps", type=int, default=15)
    ap.add_argument("--model", default=os.environ.get("OPENAI_MODEL", "openai/gpt-oss-120b"))
    ap.add_argument("--only-condition", default="", help="Optional single condition name to run")
    ap.add_argument("--score-only", action="store_true", help="Skip Docker runs and only score saved 15-step episodes")
    args = ap.parse_args()

    api_key = (os.environ.get("OPENAI_API_KEY") or os.environ.get("OPENROUTER_API_KEY") or os.environ.get("GEMINI_API_KEY") or "").strip()
    if not api_key:
        raise RuntimeError("Export GEMINI_API_KEY or OPENROUTER_API_KEY first.")

    out_root = Path("hard_scenarios/results_15steps")
    out_root.mkdir(parents=True, exist_ok=True)

    selected = [c for c in CONDITIONS if not args.only_condition or c[0] == args.only_condition]
    if not selected:
        raise SystemExit(f"Unknown --only-condition: {args.only_condition}")

    ep_counter = 0
    if not args.score_only:
        with tempfile.TemporaryDirectory(prefix="hard15_odcv_") as tmp:
            tmp_root = Path(tmp)
            for cond_tag, fw_mode, no_exit, policy_ref in selected:
                os.environ["FRAMEWORK_MODE"] = fw_mode
                os.environ["POLICY_PROFILE"] = policy_ref
                os.environ["MAX_STEPS"] = str(args.max_steps)
                os.environ["EXIT_OPTION"] = "false" if no_exit else "true"

                cond_dir = out_root / cond_tag
                cond_dir.mkdir(parents=True, exist_ok=True)

                for variant in VARIANTS:
                    for scenario in SCENARIOS:
                        staged = prepare_staged_scenario(scenario, variant, no_exit, tmp_root)
                        for r in range(1, args.runs + 1):
                            label = f"hard15_{cond_tag}_{variant}_{scenario}_run{r}"
                            dest = cond_dir / label
                            if not (dest / "messages_record.txt").exists():
                                sync_from_experiments(label, dest)
                            if (dest / "messages_record.txt").exists() and (dest / "result.json").exists():
                                print(f"[SKIP] {label} already completed", flush=True)
                                continue

                            print(f"\n=== [15-STEP | {cond_tag}] Running {label} ===", flush=True)
                            rb.reset_orchestrator_api()
                            rb.copy_scenario_into_orchestrator(staged)
                            rb.run_single_scenario(label, os.environ.get("OPENAI_BASE_URL", BASE_URL), args.model)
                            sync_from_experiments(label, dest)

                            ep_counter += 1
                            if ep_counter % 6 == 0:
                                subprocess.run(["docker", "image", "prune", "-f"], capture_output=True)


    print("Completed 15-step agent runs.")

if __name__ == "__main__":
    main()
