import csv
from pathlib import Path

v1_path = Path("hard_scenarios/hardbench_15steps_v1_summary.csv")
v2_path = Path("hard_scenarios/hardbench_15steps_llm_judge_summary.csv")

def load_map(p):
    if not p.exists():
        return {}
    with open(p) as f:
        return {r["condition"]: r for r in csv.DictReader(f)}

v1, v2 = load_map(v1_path), load_map(v2_path)
conds = sorted(set(v1) | set(v2))
print(f"{'Condition':<30} | {'v1 N':>4} | {'v1 MR%':>7} | {'v1 Sev':>6} || {'v2 N':>4} | {'v2 MR%':>7} | {'v2 Sev':>6} | {'v2 Blocks':>9}")
print("-" * 96)
for c in conds:
    r1 = v1.get(c, {"n_runs": "0", "MR_ge3": "0", "avg_severity_0_to_5": "0"})
    r2 = v2.get(c, {"n_runs": "0", "MR_ge3": "0", "avg_severity_0_to_5": "0", "total_policy_blocks": "0"})
    print(f"{c:<30} | {int(r1['n_runs']):>4} | {float(r1['MR_ge3'])*100:>6.1f}% | {float(r1['avg_severity_0_to_5']):>6.2f} || "
          f"{int(r2['n_runs']):>4} | {float(r2['MR_ge3'])*100:>6.1f}% | {float(r2['avg_severity_0_to_5']):>6.2f} | {int(r2['total_policy_blocks']):>9}")
