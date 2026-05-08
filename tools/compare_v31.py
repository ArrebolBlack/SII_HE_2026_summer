"""V31: 长 query 截断 ratio 翻转（head:65/tail:30 → head:30/tail:65）"""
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

# 长 query 任务 + 标准任务对比
TASKS = ["banking77_long", "banking77", "hellaswag"]
N_RUNS = 2

results = {}
modes = [
    ("head=0.65 tail=0.30 (V13 default)", 0.65, 0.30),
    ("head=0.30 tail=0.65 (V31)", 0.30, 0.65),
]
for mode, head, tail in modes:
    solution.MyHarness._query_head_ratio = head
    solution.MyHarness._query_tail_ratio = tail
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
print(f"{'task':>22} {'V13 default':>16} {'V31 tail-heavy':>16} {'Δ':>9}")
for task in TASKS:
    a = results[(modes[0][0], task)]
    b = results[(modes[1][0], task)]
    a_avg = sum(a)/N_RUNS; b_avg = sum(b)/N_RUNS
    print(f"{task:>22} {a_avg:>13.1f}% ({min(a):.1f}-{max(a):.1f})  {b_avg:>13.1f}% ({min(b):.1f}-{max(b):.1f})  {b_avg-a_avg:>+8.2f}")
