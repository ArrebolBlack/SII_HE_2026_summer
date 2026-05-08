"""V25b 全面对比：V22 baseline vs V25(centroid Stage B) vs V25b(全路径仲裁)"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import solution
from tools.run_all import evaluate_task


class A:
    workers = 20
    max_prompt_tokens = 2048


# 6 个低分/中分任务，覆盖 V17 路径 + 单阶段路径
TASKS = [
    "go_emotions",       # 28类 → V17 + V25 prior
    "newsgroups20",      # 20类 → V17 + V25 prior
    "medical_abstracts", # 5类 → 单阶段 + V25b
    "emotion",           # 6类 → 单阶段 + V25b
    "trec",              # 6类 → 单阶段 + V25b
    "ag_news",           # 4类 → 单阶段 + V25b
]
N_RUNS = 1

results = {}
modes = [
    ("V22 baseline", False, False),
    ("V25b full", True, True),
]

for mode, p_enabled, a_enabled in modes:
    solution.MyHarness._centroid_prior_enabled = p_enabled
    solution.MyHarness._centroid_arbitrate_enabled = a_enabled
    print(f"\n=== {mode} (prior={p_enabled} arbitrate={a_enabled}) ===")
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
print(f"{'task':>22} {'V22':>9} {'V25b':>9} {'Δ':>7}")
total_v22 = 0; total_v25b = 0; n = 0
for task in TASKS:
    v22 = sum(results[("V22 baseline", task)]) / N_RUNS
    v25b = sum(results[("V25b full", task)]) / N_RUNS
    print(f"{task:>22} {v22:>8.1f}% {v25b:>8.1f}% {v25b-v22:>+7.1f}")
    total_v22 += v22; total_v25b += v25b; n += 1
print(f"{'AVG':>22} {total_v22/n:>8.1f}% {total_v25b/n:>8.1f}% {(total_v25b-total_v22)/n:>+7.2f}")
