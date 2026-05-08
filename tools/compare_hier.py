"""分治粗筛 vs V4-G2 对比，跑 banking77 / clinc150 / banking77_injection"""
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
TASKS = ["banking77", "clinc150", "banking77_injection"]

results = {}
for mode in ["G2 (single)", "G3 (hierarchical)"]:
    solution.MyHarness._hierarchical_enabled = mode.startswith("G3")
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
print(f"{'task':>22} {'G2':>8} {'G3':>8} {'Δ':>8} {'time G2':>9} {'time G3':>9}")
for task in TASKS:
    g2_r = results[("G2 (single)", task)]
    g3_r = results[("G3 (hierarchical)", task)]
    print(f"{task:>22} {g2_r['accuracy']:>7.1f}% {g3_r['accuracy']:>7.1f}% "
          f"{g3_r['accuracy']-g2_r['accuracy']:>+7.1f} "
          f"{g2_r['elapsed']:>8.0f}s {g3_r['elapsed']:>8.0f}s")
