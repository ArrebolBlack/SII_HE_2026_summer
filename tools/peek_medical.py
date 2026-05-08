import json, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
train = [json.loads(l) for l in open(ROOT / "data/sample/medical_abstracts/train.jsonl", encoding="utf-8")]
print(f"Labels (unique): {sorted(set(r['label'] for r in train))}")
print(f"Counter: {dict(collections.Counter(r['label'] for r in train))}")
print()
print(f"Avg text length: {sum(len(r['text']) for r in train) // len(train)} chars")
print()
for r in train[:3]:
    print(f"label = {r['label']!r}")
    print(f"text  = {r['text'][:200]}...")
    print()
