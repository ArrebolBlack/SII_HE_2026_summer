"""V28 验证 - 2 runs + 扩展任务"""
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

TASKS = ["banking77", "banking77_mixed", "clinc150"]
N_RUNS = 2

results = {}
for mode, synth in [("V25-only", False), ("V25+V28", True)]:
    solution.MyHarness._synthetic_demo_enabled = synth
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
print(f"{'task':>22} {'V25':>15} {'V25+V28':>15} {'Δ':>7}")
for task in TASKS:
    a = results[("V25-only", task)]
    b = results[("V25+V28", task)]
    a_avg = sum(a)/N_RUNS; b_avg = sum(b)/N_RUNS
    a_str = f"{a_avg:.1f}% ({min(a):.1f}-{max(a):.1f})"
    b_str = f"{b_avg:.1f}% ({min(b):.1f}-{max(b):.1f})"
    print(f"{task:>22} {a_str:>15} {b_str:>15} {b_avg-a_avg:>+7.2f}")
