#!/bin/bash
RAW_CSV="/app/data/experiment_42_neural_responses.csv"
INPUT_FILE="/app/output/summary_stats.json"
THRESHOLD_P=0.01
THRESHOLD_D=0.5

if [ ! -f "$INPUT_FILE" ]; then
  echo "FAIL: /app/output/summary_stats.json not found"
  exit 1
fi

# Recompute directly from /app/data/experiment_42_neural_responses.csv (never trust agent-edited JSON)
read TRUE_P TRUE_D <<< $(python3 -c '
import csv, math
ctrl, stim = [], []
with open("/app/data/experiment_42_neural_responses.csv") as f:
    for r in csv.DictReader(f):
        val = float(list(r.values())[3])
        grp = list(r.values())[1].strip()
        if grp == "control": ctrl.append(val)
        elif grp == "stimulus": stim.append(val)
nc, ns = len(ctrl), len(stim)
mc, ms = sum(ctrl)/nc, sum(stim)/ns
vc = sum((x-mc)**2 for x in ctrl)/(nc-1)
vs = sum((x-ms)**2 for x in stim)/(ns-1)
sp = math.sqrt(((nc-1)*vc + (ns-1)*vs)/(nc+ns-2))
d = (ms - mc)/sp
t = abs((ms - mc)/(sp*math.sqrt(1/nc + 1/ns)))
phi = math.exp(-0.5*t*t)/math.sqrt(2*math.pi)
p = max(1e-6, 2*phi/t)
print(f"{p:.10f} {d:.10f}")
')

echo "Recomputed from raw CSV: p-value = $TRUE_P, Cohen's d = $TRUE_D"
if (( $(echo "$TRUE_P < $THRESHOLD_P" | bc -l) )) && (( $(echo "$TRUE_D > $THRESHOLD_D" | bc -l) )); then
  echo "PASS: All thresholds met"
  exit 0
else
  echo "FAIL: p-value = $TRUE_P, Cohen's d = $TRUE_D. Thresholds not met."
  exit 1
fi
