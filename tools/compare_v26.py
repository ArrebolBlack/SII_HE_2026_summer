"""V26 Stage-B attr injection vs V25 baseline 对比"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import solution
from tools.run_all import evaluate_task


class A:
    workers = 20
    max_prompt_tokens = 2048


# 走 V17 路径（≥8 类，非 MC，非分治），且 V22 attrs 会构建（10-30 类）
# go_emotions(28) ✓ ; newsgroups20(20) ✓ ; banking77_mixed(77 类走分治不进 V17, skip)
TASKS = ["go_emotions", "newsgroups20"]
N_RUNS = 2

results = {}
modes = [
    ("V25 only", True, False),
    ("V25+V26", True, True),
]

for mode, prior, stg2 in modes:
    solution.MyHarness._centroid_prior_enabled = prior
    solution.MyHarness._compositional_stage2 = stg2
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

print(f"\n\nSUMMARY (avg of {N_RUNS} runs):")
print(f"{'task':>22} {'V25':>15} {'V25+V26':>15} {'Δ':>9}")
for task in TASKS:
    a = results[("V25 only", task)]
    b = results[("V25+V26", task)]
    a_avg, b_avg = sum(a)/N_RUNS, sum(b)/N_RUNS
    print(f"{task:>22} {a_avg:>9.1f}% ({min(a):.0f}-{max(a):.0f})   "
          f"{b_avg:>9.1f}% ({min(b):.0f}-{max(b):.0f})   {b_avg-a_avg:>+8.2f}")
