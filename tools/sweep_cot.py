"""
CoT 强度扫描：跑 banking77 + emotion，对 4 个 _cot_words_limit 值对比。
  10  / 25 (current) / 60 / 999 (no limit)
"""
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import solution
from tools.run_all import evaluate_task

LIMITS = [10, 25, 60, 999]
TASKS = ["banking77", "emotion"]


class Args:
    workers = 20
    max_prompt_tokens = 2048


args = Args()

print(f"\n{'limit':>10} {'task':>22} {'acc':>8} {'p_tk':>6} {'c_tk':>6} {'time':>6}")
print("-" * 70)
results = {}
for n in LIMITS:
    solution.MyHarness._cot_words_limit = n
    for task in TASKS:
        train_p = ROOT / f"data/sample/{task}/train.jsonl"
        test_p = ROOT / f"data/sample/{task}/test.jsonl"
        r = evaluate_task(task, train_p, test_p, args, run_idx=0)
        results[(n, task)] = r
        n_calls = r["total"]
        p_tk = r["tokens"]["prompt"] // n_calls
        c_tk = r["tokens"]["completion"] / n_calls
        print(f"{n:>10} {task:>22} {r['accuracy']:>7.1f}% {p_tk:>6} {c_tk:>6.1f} {r['elapsed']:>5.0f}s")

print("\nSummary:")
for task in TASKS:
    accs = [results[(n, task)]["accuracy"] for n in LIMITS]
    print(f"  {task}: " + ", ".join(f"limit={n}:{a:.1f}%" for n, a in zip(LIMITS, accs)))
