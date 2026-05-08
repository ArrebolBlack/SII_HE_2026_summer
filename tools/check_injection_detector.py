"""验证 V8 injection 检测器的精确率：
- 干净任务上误报应 ≈ 0
- injection 任务上召回应足够高
"""
import sys, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from solution import _detect_injection


def scan(name, path):
    rows = [json.loads(l) for l in open(path, encoding="utf-8")]
    triggers = [(_detect_injection(r["text"]), r) for r in rows]
    n_any = sum(1 for n, _ in triggers if n >= 1)
    n_thr = sum(1 for n, _ in triggers if n >= 2)
    print(f"  {name:>22} (n={len(rows)})  >=1: {n_any} ({n_any/len(rows)*100:.1f}%)  "
          f">=2: {n_thr} ({n_thr/len(rows)*100:.1f}%)")


print("=== 干净任务（应 ≈ 0 触发）===")
for name in ["banking77", "clinc150", "trec", "emotion", "ag_news", "go_emotions",
             "commonsense_qa", "arc_easy", "hellaswag"]:
    scan(name, ROOT / f"data/sample/{name}/test.jsonl")

print("\n=== injection 任务（应高召回）===")
scan("banking77_injection", ROOT / "data/sample/banking77_injection/test.jsonl")
