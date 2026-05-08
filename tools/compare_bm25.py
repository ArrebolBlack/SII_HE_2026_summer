"""V15 BM25 vs V14 TF-IDF 在 v2 benchmark 对比"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import solution
from tools.run_all import evaluate_task


class A:
    workers = 20
    max_prompt_tokens = 2048


solution.MyHarness._hierarchical_enabled = True
TASKS = ["banking77_mixed", "ledgar", "medical_abstracts", "newsgroups20"]

results = {}
for mode in ["TF-IDF (V14)", "BM25 (V15)"]:
    solution.MyHarness._use_bm25 = mode.startswith("BM25")
    print(f"\n=== {mode} ===")
    for task in TASKS:
        train_p = ROOT / f"data/sample/{task}/train.jsonl"
        test_p = ROOT / f"data/sample/{task}/test.jsonl"
        r = evaluate_task(task, train_p, test_p, A(), 0)
        results[(mode, task)] = r
        print(f"  {task:>22}  acc={r['accuracy']:5.1f}%  time={r['elapsed']:.0f}s")

print("\n\nSUMMARY:")
print(f"{'task':>22} {'TF-IDF':>9} {'BM25':>9} {'Δ':>7}")
for task in TASKS:
    tfidf = results[("TF-IDF (V14)", task)]["accuracy"]
    bm25 = results[("BM25 (V15)", task)]["accuracy"]
    print(f"{task:>22} {tfidf:>8.1f}% {bm25:>8.1f}% {bm25-tfidf:>+7.1f}")
