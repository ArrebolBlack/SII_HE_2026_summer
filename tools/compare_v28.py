"""V28 Synthetic Demo Augmentation vs V25 baseline"""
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

# 影响 V28 的任务（8-80 类，非 MC）
TASKS = ["banking77", "go_emotions", "newsgroups20"]
N_RUNS = 1

results = {}
for mode, synth_enabled in [("V25-only", False), ("V25 + V28", True)]:
    solution.MyHarness._synthetic_demo_enabled = synth_enabled
    print(f"\n=== {mode} (synth={synth_enabled}) ===")
    for task in TASKS:
        train_p = ROOT / f"data/sample/{task}/train.jsonl"
        test_p = ROOT / f"data/sample/{task}/test.jsonl"
        accs = []
        for run in range(N_RUNS):
            r = evaluate_task(task, train_p, test_p, A(), run)
            accs.append(r['accuracy'])
            print(f"  {task:>22}  acc={r['accuracy']:5.1f}%  time={r['elapsed']:.0f}s")
        results[(mode, task)] = accs

print("\n\nSUMMARY:")
print(f"{'task':>22} {'V25':>11} {'V25+V28':>11} {'Δ':>7}")
for task in TASKS:
    a = sum(results[("V25-only", task)])/N_RUNS
    b = sum(results[("V25 + V28", task)])/N_RUNS
    print(f"{task:>22} {a:>10.1f}% {b:>10.1f}% {b-a:>+7.1f}")
