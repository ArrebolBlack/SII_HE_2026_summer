"""
α 扫描：词级 vs 字符 n-gram 融合权重。
α=1.0 = 纯词级（等同 V5），α=0.0 = 纯字符级。
跑 banking77 + emotion + go_emotions。
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import solution
from tools.run_all import evaluate_task


class Args:
    workers = 20
    max_prompt_tokens = 2048


args = Args()
ALPHAS = [1.0, 0.8, 0.6, 0.5, 0.3]
TASKS = ["banking77", "emotion", "go_emotions"]
# 跑分治分支以触发 V5 流水（看 V6 在分治内的影响）
solution.MyHarness._hierarchical_enabled = True

print(f"\n{'alpha':>8} {'task':>20} {'acc':>8} {'time':>6}")
print("-" * 50)
results = {}
for a in ALPHAS:
    solution.MyHarness._retrieval_alpha = a
    for task in TASKS:
        train_p = ROOT / f"data/sample/{task}/train.jsonl"
        test_p = ROOT / f"data/sample/{task}/test.jsonl"
        r = evaluate_task(task, train_p, test_p, args, run_idx=0)
        results[(a, task)] = r
        print(f"{a:>8.2f} {task:>20} {r['accuracy']:>7.1f}% {r['elapsed']:>5.0f}s")

print("\nSummary:")
for task in TASKS:
    print(f"  {task}: " + ", ".join(f"α={a}:{results[(a,task)]['accuracy']:.1f}%" for a in ALPHAS))
