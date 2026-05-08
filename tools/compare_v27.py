"""V27 hierarchical centroid supplement vs V25-only baseline"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import solution
from tools.run_all import evaluate_task


class A:
    workers = 20
    max_prompt_tokens = 2048


solution.MyHarness._hierarchical_enabled = True

# 走分治路径的任务（>30 类）
TASKS = ["banking77", "banking77_mixed", "clinc150"]
N_RUNS = 1

results = {}
modes = [
    ("V25-only (no V27)", False),
    ("V25 + V27", True),
]

for mode, hier_cent in modes:
    solution.MyHarness._hier_centroid_supplement = hier_cent
    print(f"\n=== {mode} (hier_cent={hier_cent}) ===")
    for task in TASKS:
        train_p = ROOT / f"data/sample/{task}/train.jsonl"
        test_p = ROOT / f"data/sample/{task}/test.jsonl"
        accs = []
        for run in range(N_RUNS):
            r = evaluate_task(task, train_p, test_p, A(), run)
            accs.append(r['accuracy'])
            print(f"  {task:>22}  acc={r['accuracy']:5.1f}%  time={r['elapsed']:.0f}s")
        results[(mode, task)] = accs

print(f"\nSUMMARY:")
print(f"{'task':>22} {'V25-only':>11} {'V25+V27':>11} {'Δ':>7}")
for task in TASKS:
    a = sum(results[("V25-only (no V27)", task)])/N_RUNS
    b = sum(results[("V25 + V27", task)])/N_RUNS
    print(f"{task:>22} {a:>10.1f}% {b:>10.1f}% {b-a:>+7.1f}")
