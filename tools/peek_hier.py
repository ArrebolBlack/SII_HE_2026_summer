"""分治粗筛 sanity check：手动看一条 banking77 的执行轨迹"""
import sys
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import solution
from llm_client import call_llm, count_tokens, count_messages_tokens

solution.MyHarness._hierarchical_enabled = True

train = [json.loads(l) for l in open(ROOT / "data/sample/banking77/train.jsonl", encoding="utf-8")]
test = [json.loads(l) for l in open(ROOT / "data/sample/banking77/test.jsonl", encoding="utf-8")][:3]

h = solution.MyHarness(call_llm, count_tokens, count_messages_tokens, 2048)
for it in train:
    h.update(it["text"], it["label"])
h._build_index()

print(f"n_labels = {len(h._labels)}")
print(f"hier_threshold = {h._hier_label_threshold}, will_run_hier = {len(h._labels) > h._hier_label_threshold}\n")

for it in test:
    print(f"\n=== query: {it['text'][:80]}...")
    print(f"true label: {it['label']}")

    # 看排序后的标签前 10 个
    ranked = h._rank_labels_by_query(it["text"])
    print(f"top-10 ranked labels: {ranked[:10]}")
    print(f"true label rank: {ranked.index(it['label']) + 1 if it['label'] in ranked else 'N/A'}")

    # 跑分治
    pred = h.predict(it["text"])
    print(f"pred: {pred}")
    print(f"correct: {pred == it['label']}")
