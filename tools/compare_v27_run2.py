"""V27 banking77 第二轮"""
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

results = {}
for mode, hier_cent in [("V25-only", False), ("V25+V27", True)]:
    solution.MyHarness._hier_centroid_supplement = hier_cent
    print(f"\n=== {mode} ===")
    train_p = ROOT / "data/sample/banking77/train.jsonl"
    test_p = ROOT / "data/sample/banking77/test.jsonl"
    accs = []
    for run in range(2):
        time.sleep(2)  # 缓解限流
        r = evaluate_task("banking77", train_p, test_p, A(), run)
        accs.append(r['accuracy'])
        print(f"  banking77 run{run+1} acc={r['accuracy']:.1f}% time={r['elapsed']:.0f}s")
    results[mode] = accs

print(f"\nSUMMARY:")
print(f"V25-only banking77: {results['V25-only']}, avg={sum(results['V25-only'])/2:.2f}%")
print(f"V25+V27  banking77: {results['V25+V27']}, avg={sum(results['V25+V27'])/2:.2f}%")
print(f"Δ avg: {sum(results['V25+V27'])/2 - sum(results['V25-only'])/2:+.2f}")
