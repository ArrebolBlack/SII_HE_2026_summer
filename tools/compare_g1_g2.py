"""
G1 (两阶段) vs G2 (CoT lite) 对比，跑 banking77 + emotion + go_emotions + injection
"""
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import solution
from tools.run_all import evaluate_task


class Args:
    workers = 20
    max_prompt_tokens = 2048


args = Args()
TASKS = ["banking77", "emotion", "go_emotions", "banking77_injection"]

results = {}
for mode in ["G2 (single-stage)", "G1 (two-stage)"]:
    solution.MyHarness._two_stage_enabled = (mode.startswith("G1"))
    print(f"\n=== {mode} ===")
    for task in TASKS:
        train_p = ROOT / f"data/sample/{task}/train.jsonl"
        test_p = ROOT / f"data/sample/{task}/test.jsonl"
        r = evaluate_task(task, train_p, test_p, args, run_idx=0)
        n_calls = r["total"]
        p_tk = r["tokens"]["prompt"] // n_calls
        c_tk = r["tokens"]["completion"] / n_calls
        results[(mode, task)] = r
        print(f"  {task:>22}  acc={r['accuracy']:5.1f}%  ptk/req={p_tk}  ctk/req={c_tk:.1f}  time={r['elapsed']:.0f}s")

print("\n\nSUMMARY:")
print(f"{'task':>22} {'G2':>8} {'G1':>8} {'Δ':>8}")
for task in TASKS:
    g2 = results[("G2 (single-stage)", task)]["accuracy"]
    g1 = results[("G1 (two-stage)", task)]["accuracy"]
    print(f"{task:>22} {g2:>7.1f}% {g1:>7.1f}% {g1-g2:>+7.1f}")
