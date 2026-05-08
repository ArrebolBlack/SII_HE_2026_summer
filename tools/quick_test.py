"""快速测 4 个代表任务"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import solution
solution.MyHarness._hierarchical_enabled = True
from tools.run_all import evaluate_task


class A:
    workers = 20
    max_prompt_tokens = 2048


for task in ["banking77_injection", "banking77", "clinc150"]:
    train_p = ROOT / f"data/sample/{task}/train.jsonl"
    test_p = ROOT / f"data/sample/{task}/test.jsonl"
    r = evaluate_task(task, train_p, test_p, A(), 0)
    print(f"{task:>22}  acc={r['accuracy']:5.1f}%  time={r['elapsed']:.0f}s")
