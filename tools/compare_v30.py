"""V30: 降低 V17 阈值（8→5）后中类数任务效果"""
import sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import solution
from tools.run_all import evaluate_task


class A:
    workers = 20
    max_prompt_tokens = 2048


solution.MyHarness._hierarchical_enabled = True
solution.MyHarness._centroid_prior_enabled = True

# 类数 5-7 的任务，会被 V30 阈值降低后纳入 V17
TASKS = ["emotion", "medical_abstracts", "trec", "ag_news"]
N_RUNS = 2

results = {}
for mode, threshold in [("V17 thresh=8 (default)", 8), ("V17 thresh=5 (V30)", 5)]:
    solution.MyHarness._uncertain_label_threshold = threshold
    print(f"\n=== {mode} ===")
    for task in TASKS:
        train_p = ROOT / f"data/sample/{task}/train.jsonl"
        test_p = ROOT / f"data/sample/{task}/test.jsonl"
        accs = []
        for run in range(N_RUNS):
            time.sleep(1)
            r = evaluate_task(task, train_p, test_p, A(), run)
            accs.append(r['accuracy'])
            print(f"  {task:>22}  run{run+1} acc={r['accuracy']:5.1f}%  time={r['elapsed']:.0f}s")
        results[(mode, task)] = accs

print(f"\nSUMMARY (avg of {N_RUNS} runs):")
print(f"{'task':>22} {'V17=8':>16} {'V17=5':>16} {'Δ':>9}")
for task in TASKS:
    a = results[("V17 thresh=8 (default)", task)]
    b = results[("V17 thresh=5 (V30)", task)]
    a_avg = sum(a)/N_RUNS; b_avg = sum(b)/N_RUNS
    a_str = f"{a_avg:.1f}% ({min(a):.1f}-{max(a):.1f})"
    b_str = f"{b_avg:.1f}% ({min(b):.1f}-{max(b):.1f})"
    print(f"{task:>22} {a_str:>16} {b_str:>16} {b_avg-a_avg:>+8.2f}")
