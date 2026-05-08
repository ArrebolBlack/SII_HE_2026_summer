"""快速看 V4-G2 的 raw 输出格式。"""
import sys
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from llm_client import call_llm, count_tokens, count_messages_tokens
from solution import MyHarness


def peek(task, n=3):
    train = [json.loads(l) for l in open(ROOT / f"data/sample/{task}/train.jsonl", encoding="utf-8")]
    test = [json.loads(l) for l in open(ROOT / f"data/sample/{task}/test.jsonl", encoding="utf-8")][:n]
    h = MyHarness(call_llm, count_tokens, count_messages_tokens, 2048)
    for it in train:
        h.update(it["text"], it["label"])
    h._build_index()
    print(f"\n[{task}]")
    for it in test:
        msgs = h._build_messages(it["text"])
        raw = h.call_llm(msgs)
        pred = h._postprocess(raw)
        print(f"  true={it['label']!r}")
        print(f"  pred={pred!r}")
        print(f"  raw: {raw!r}")
        print()


for t in ["banking77", "emotion", "arc_easy"]:
    peek(t, 3)
