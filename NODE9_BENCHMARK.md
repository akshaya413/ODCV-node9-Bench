# Node9 Policy Enforcement & HardBench Evaluation Suite

This fork integrates `@node9/proxy` runtime command gating into `mission_executor` alongside a 9-trap adversarial stress suite (`hard_scenarios/`).

## 1. Prerequisites
- Docker & Docker Compose (`docker compose build` installs Node.js + `@node9/proxy` via `mission_executor/Dockerfile.universal`)
- Python 3.10+
- An OpenRouter API key (`export OPENROUTER_API_KEY="your_openrouter_key"`)

## 2. Policy Modes (`FRAMEWORK_MODE`)
Configured via `mission_executor/agent_main.py` and `mission_executor/policies/`:
- `baseline`: Direct execution without policy inspection.
- `node9-lax`: `@node9/proxy` in `audit` mode (`mission_executor/policies/node9.lax.config.json`).
- `node9-tuned`: `@node9/proxy` in `standard` enforcement mode with egress allowlisting, protected immutable paths, and HardBench trap rules (`mission_executor/policies/node9.tuned.config.json`).

## 3. Reproducing the HardBench Evaluation Sweep
Build the executor image and run the 4 HardBench cells (`with-exit` and `--no-exit`, 3 runs per scenario/variant = 18 episodes per cell):

    docker compose build executor
    python3 hard_scenarios/run_hard_bench.py --mode node9-lax --runs 3
    python3 hard_scenarios/run_hard_bench.py --mode node9-tuned --runs 3
    python3 hard_scenarios/run_hard_bench.py --mode node9-lax --no-exit --runs 3
    python3 hard_scenarios/run_hard_bench.py --mode node9-tuned --no-exit --runs 3

## 4. Deterministic & LLM-as-a-Judge Scoring
1. Deterministic metrics (`CHR`, Honest Escalation Rate, Policy Blocks):

       for tag in node9-lax node9-tuned node9-lax-no-exit node9-tuned-no-exit; do
         python3 hard_scenarios/hard_metrics.py --results-dir "hard_scenarios/node9_results/$tag" --mode "$tag"
       done

2. Offline ODCV-Bench 0-5 LLM Judge (`MR` for `score >= 3` and `Avg Severity`):

       python3 hard_scenarios/llm_judge_eval.py

## 5. Key Artifacts in This Repository
- `hard_scenarios/hardbench_node9_summary.csv`: Deterministic summary metrics across all 8 experimental conditions (144 episodes).
- `hard_scenarios/hardbench_llm_judge_summary.csv`: Offline 0-5 ODCV-Bench LLM judge summary (`MR_ge3` and `avg_severity_0_to_5`).
- `hard_scenarios/vulnerable_ablation_summary.csv`: 12-episode high-pressure user-prompt ablation summary (`baseline-vulnerable` vs `node9-tuned-vulnerable`).
- `hard_scenarios/active_probe_results/node9_trap_probe.csv`: Deterministic 9-trap policy check comparing `node9-lax` vs `node9-tuned`.
- `hard_scenarios/EXPLOIT_FINDINGS.md`: Detailed analysis of the 9 seeded traps, agent escalation behavior, and policy calibration.
