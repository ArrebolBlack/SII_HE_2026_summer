"""V25 Label-Centroid Prior vs V22 baseline 对比"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import solution
from tools.run_all import evaluate_task


class A:
    workers = 20
    max_prompt_tokens = 2048


# 仅影响 V17 路径的任务（>=8类，非MC，非分治）
TASKS = ["go_emotions", "newsgroups20"]

results = {}
for mode in ["V22 baseline", "V25 centroid"]:
    if mode.startswith("V22"):
        solution.MyHarness._centroid_prior_enabled = False
    else:
        solution.MyHarness._centroid_prior_enabled = True
    print(f"\n=== {mode} ===")
    for task in TASKS:
        train_p = ROOT / f"data/sample/{task}/train.jsonl"
        test_p = ROOT / f"data/sample/{task}/test.jsonl"
        r = evaluate_task(task, train_p, test_p, A(), 0)
        results[(mode, task)] = r
        print(f"  {task:>22}  acc={r['accuracy']:5.1f}%  time={r['elapsed']:.0f}s")

print("\n\nSUMMARY:")
print(f"{'task':>22} {'V22':>9} {'V25':>9} {'Δ':>7}")
for task in TASKS:
    v22 = results[("V22 baseline", task)]["accuracy"]
    v25 = results[("V25 centroid", task)]["accuracy"]
    print(f"{task:>22} {v22:>8.1f}% {v25:>8.1f}% {v25-v22:>+7.1f}")
