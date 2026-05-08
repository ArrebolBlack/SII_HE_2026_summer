"""V29 Stage-B Prototypical Demo vs V25-only baseline"""
import sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import solution
from tools.run_all import evaluate_task


class A:
    workers = 20
    max_prompt_tokens = 2048


# V29 影响 Stage B 路径，主要是 V17 LOW + 分治 Stage 2
solution.MyHarness._hierarchical_enabled = True
TASKS = ["go_emotions", "newsgroups20", "banking77"]
N_RUNS = 2

results = {}
for mode, proto in [("V25-only", False), ("V25+V29", True)]:
    solution.MyHarness._stage2_prototype_demos = proto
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
print(f"{'task':>22} {'V25':>15} {'V25+V29':>15} {'Δ':>9}")
for task in TASKS:
    a = results[("V25-only", task)]
    b = results[("V25+V29", task)]
    a_avg = sum(a)/N_RUNS; b_avg = sum(b)/N_RUNS
    a_str = f"{a_avg:.1f}% ({min(a):.1f}-{max(a):.1f})"
    b_str = f"{b_avg:.1f}% ({min(b):.1f}-{max(b):.1f})"
    print(f"{task:>22} {a_str:>15} {b_str:>15} {b_avg-a_avg:>+8.2f}")
