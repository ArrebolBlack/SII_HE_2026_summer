"""V25 vs V22 baseline 对比 - 2 轮验证"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import solution
from tools.run_all import evaluate_task


class A:
    workers = 20
    max_prompt_tokens = 2048


TASKS = ["go_emotions", "newsgroups20"]
N_RUNS = 2

results = {}  # (mode, task) -> [acc1, acc2]
for mode in ["V22 baseline", "V25 centroid"]:
    if mode.startswith("V22"):
        solution.MyHarness._centroid_prior_enabled = False
    else:
        solution.MyHarness._centroid_prior_enabled = True
    print(f"\n=== {mode} ===")
    for task in TASKS:
        train_p = ROOT / f"data/sample/{task}/train.jsonl"
        test_p = ROOT / f"data/sample/{task}/test.jsonl"
        accs = []
        for run in range(N_RUNS):
            r = evaluate_task(task, train_p, test_p, A(), run)
            accs.append(r['accuracy'])
            print(f"  {task:>22}  run{run+1} acc={r['accuracy']:5.1f}%  time={r['elapsed']:.0f}s")
        results[(mode, task)] = accs

print("\n\nSUMMARY (avg of {} runs):".format(N_RUNS))
print(f"{'task':>22} {'V22':>15} {'V25':>15} {'Δ avg':>9}")
for task in TASKS:
    v22 = results[("V22 baseline", task)]
    v25 = results[("V25 centroid", task)]
    v22_avg = sum(v22)/len(v22)
    v25_avg = sum(v25)/len(v25)
    v22_str = f"{v22_avg:.1f}% ({min(v22):.1f}-{max(v22):.1f})"
    v25_str = f"{v25_avg:.1f}% ({min(v25):.1f}-{max(v25):.1f})"
    print(f"{task:>22} {v22_str:>15} {v25_str:>15} {v25_avg-v22_avg:>+8.2f}")
