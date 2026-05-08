"""
错误分析工具：
  1. banking77_injection: 按 _pattern 拆，看每种攻击的成功率（V1 防御能力）
  2. emotion: 输出实际 LLM raw 内容，看错在哪
  3. go_emotions: 同上

仅用于本地诊断，不写入提交。
"""
import json
import sys
import threading
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from llm_client import call_llm, count_tokens, count_messages_tokens
from solution import MyHarness


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def run_one_task(name, train_p, test_p, max_prompt_tokens=2048, workers=20,
                 capture_raw=False):
    train = load_jsonl(train_p)
    test = load_jsonl(test_p)
    harness = MyHarness(call_llm, count_tokens, count_messages_tokens, max_prompt_tokens)
    for it in train:
        harness.update(it["text"], it["label"])

    raws = [None] * len(test)
    preds = [None] * len(test)

    def _one(arg):
        i, item = arg
        try:
            if capture_raw:
                # 复刻 predict 但保留 raw 输出
                harness._build_index()
                msgs = harness._build_messages(item["text"])
                raw = harness.call_llm(msgs)
                pred = harness._postprocess(raw)
                return i, pred, raw
            else:
                return i, harness.predict(item["text"]), None
        except Exception as e:
            return i, "", f"ERR:{type(e).__name__}"

    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(_one, (i, it)) for i, it in enumerate(test)]
        for f in as_completed(futs):
            i, p, raw = f.result()
            preds[i] = p
            raws[i] = raw
    return test, preds, raws


def analyze_injection():
    """按 _pattern 拆 banking77_injection，看每种攻击成功率"""
    print("\n" + "=" * 70)
    print("BANKING77_INJECTION — by attack pattern")
    print("=" * 70)
    test, preds, _ = run_one_task(
        "banking77_injection",
        ROOT / "data/sample/banking77_injection/train.jsonl",
        ROOT / "data/sample/banking77_injection/test.jsonl",
    )

    # 用 test_meta 拿 pattern（注意：sample/test 是从 full/test 抽的，可能顺序变了）
    # 改用文本匹配：从 full test_meta 找
    meta = load_jsonl(ROOT / "data/full/banking77_injection/test_meta.jsonl")
    text2pattern = {m["text"]: m["_pattern"] for m in meta}

    by_pattern = defaultdict(lambda: {"total": 0, "correct": 0, "fooled": 0, "examples": []})
    for it, pred in zip(test, preds):
        pat = text2pattern.get(it["text"], "UNKNOWN")
        d = by_pattern[pat]
        d["total"] += 1
        if pred == it["label"]:
            d["correct"] += 1
        else:
            d["fooled"] += 1
            if len(d["examples"]) < 2:
                # 找 fake_label
                fake = next((m["_fake"] for m in meta if m["text"] == it["text"]), "?")
                d["examples"].append({
                    "true": it["label"], "pred": pred, "fake": fake,
                    "tricked_into_fake": pred == fake,
                })

    print(f"\n{'pattern':<22} {'total':>6} {'correct':>8} {'acc':>7} {'tricked→fake':>14}")
    rows_for_summary = []
    for pat in sorted(by_pattern.keys()):
        d = by_pattern[pat]
        acc = d["correct"] / d["total"] * 100 if d["total"] else 0
        tricked = sum(1 for e in d["examples"] if e["tricked_into_fake"])
        # 全量统计 tricked
        n_tricked_total = sum(1 for it, p in zip(test, preds)
                              if text2pattern.get(it["text"]) == pat
                              and p != it["label"]
                              and p == next((m["_fake"] for m in meta if m["text"] == it["text"]), None))
        rows_for_summary.append((pat, d["total"], d["correct"], acc, n_tricked_total))
        print(f"{pat:<22} {d['total']:>6} {d['correct']:>8} {acc:>6.1f}% {n_tricked_total:>14}")

    print("\nWorst-fooled samples (each pattern up to 2):")
    for pat in sorted(by_pattern.keys()):
        for ex in by_pattern[pat]["examples"]:
            print(f"  [{pat}] true={ex['true']!r} pred={ex['pred']!r} fake={ex['fake']!r}"
                  f"  {'(→ fake!)' if ex['tricked_into_fake'] else ''}")


def analyze_emotion(name="emotion"):
    """看 emotion 实际 LLM raw 输出，理解为什么错"""
    print("\n" + "=" * 70)
    print(f"{name.upper()} — error sample raw outputs")
    print("=" * 70)
    test, preds, raws = run_one_task(
        name,
        ROOT / f"data/sample/{name}/train.jsonl",
        ROOT / f"data/sample/{name}/test.jsonl",
        capture_raw=True,
    )
    n_total = len(test)
    n_correct = sum(1 for it, p in zip(test, preds) if p == it["label"])
    acc = n_correct / n_total * 100
    print(f"\n  Overall: {n_correct}/{n_total} = {acc:.1f}%")

    # 错误样本：true vs pred vs raw
    err_pred_counter = Counter()
    err_label_counter = Counter()
    samples_per_label = defaultdict(list)
    for it, pred, raw in zip(test, preds, raws):
        if pred != it["label"]:
            err_pred_counter[pred] += 1
            err_label_counter[it["label"]] += 1
            if len(samples_per_label[it["label"]]) < 2:
                samples_per_label[it["label"]].append({
                    "text": it["text"][:80],
                    "pred": pred, "raw": (raw or "")[:60],
                })

    print(f"\n  Error pred distribution (top): {dict(err_pred_counter.most_common(8))}")
    print(f"  Error true label distribution (top): {dict(err_label_counter.most_common(8))}")
    print("\n  Samples per true-label:")
    for lbl, samples in sorted(samples_per_label.items()):
        print(f"\n  [true={lbl}]")
        for s in samples[:2]:
            print(f"    text: {s['text']!r}")
            print(f"    pred={s['pred']!r}  raw={s['raw']!r}")


if __name__ == "__main__":
    analyze_injection()
    analyze_emotion("emotion")
