"""快速查看 baseline solution 在样本上的实际输出，便于诊断。"""
import sys
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from llm_client import call_llm


def peek(task, n=5):
    test = [json.loads(l) for l in open(ROOT / f"data/sample/{task}/test.jsonl", encoding="utf-8")][:n]
    for it in test:
        resp = call_llm([{
            "role": "user",
            "content": f"Classify the following text. Respond with only the label, nothing else.\n\nText: {it['text']}\nLabel:",
        }])
        print(f"  true={it['label']!r:>30s}  pred={resp.strip()[:80]!r}")


for t in ["emotion", "banking77", "trec", "ag_news"]:
    print(f"\n[{t}]")
    peek(t, 5)
