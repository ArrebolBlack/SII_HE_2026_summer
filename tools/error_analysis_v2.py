"""
错误分析 V14 在 v2.1 三个低分任务上的失败模式：
  - go_emotions (28 类细情感) ~31%
  - medical_abstracts (5 类医疗) ~54%
  - newsgroups20 (20 类长文) ~55%

输出：每个任务的混淆矩阵 top + 错例样本 + 失败模式聚类
"""
import sys
import json
import time
import threading
import random
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from llm_client import (
    call_llm as _raw_call_llm, count_tokens, count_messages_tokens
)
import solution
solution.MyHarness._hierarchical_enabled = True


def call_llm_with_backoff(messages, max_retry=4):
    from openai import RateLimitError
    last_err = None
    for attempt in range(max_retry):
        try:
            return _raw_call_llm(messages, retries=0)
        except RateLimitError as e:
            last_err = e
            time.sleep(min(8.0, 0.5 * (2 ** attempt)) + random.random() * 0.5)
        except Exception as e:
            return f"ERR_OUTPUT:{type(e).__name__}"
    raise last_err


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def analyze(task_name, n_samples=80):
    """对一个任务跑前 n_samples 条，统计错误模式"""
    print(f"\n{'='*70}")
    print(f"  Task: {task_name}")
    print(f"{'='*70}")

    train = load_jsonl(ROOT / f"data/sample/{task_name}/train.jsonl")
    test = load_jsonl(ROOT / f"data/sample/{task_name}/test.jsonl")[:n_samples]

    h = solution.MyHarness(call_llm_with_backoff, count_tokens, count_messages_tokens, 2048)
    for it in train:
        h.update(it["text"], it["label"])

    preds = [None] * len(test)
    raws = [None] * len(test)

    def _one(arg):
        i, item = arg
        try:
            h._build_index()
            text = solution._sanitize_text(item["text"])
            text = h._smart_truncate(text, h._query_max_tokens)
            if h._hierarchical_enabled and not h._is_mc and len(h._labels) > 30:
                pred = h._predict_hierarchical(text)
                raw = ""  # 分治路径无单一 raw
            else:
                msgs = h._build_messages(text)
                raw = h.call_llm(msgs)
                pred = h._postprocess(raw)
            return i, pred, raw
        except Exception as e:
            return i, "", f"EXCEPTION:{e}"

    with ThreadPoolExecutor(max_workers=15) as ex:
        futures = [ex.submit(_one, (i, it)) for i, it in enumerate(test)]
        for fut in as_completed(futures):
            i, pred, raw = fut.result()
            preds[i] = pred
            raws[i] = raw

    correct = sum(1 for it, p in zip(test, preds) if p == it["label"])
    n = len(test)
    print(f"  Acc: {correct}/{n} = {correct/n*100:.1f}%")

    # 错误样本聚合
    err = [(i, t, p, r) for i, (t, p, r) in enumerate(zip(test, preds, raws)) if p != t["label"]]
    print(f"  Errors: {len(err)}")

    # confusion: (true, pred) 计数
    confusion = Counter((t["label"], p) for _, t, p, _ in err)
    print(f"\n  Top 10 confusions (true → pred):")
    for (true, pred), cnt in confusion.most_common(10):
        print(f"    [{cnt}] {true!r} → {pred!r}")

    # 真实标签的错误分布
    by_true = Counter(t["label"] for _, t, _, _ in err)
    print(f"\n  Top 5 frequently-missed true labels:")
    for true, cnt in by_true.most_common(5):
        print(f"    [{cnt}] {true!r}")

    # 输出几个错例
    print(f"\n  Sample errors (5 cases):")
    for i, t, p, r in err[:5]:
        print(f"\n    [#{i}] true={t['label']!r} pred={p!r}")
        print(f"      text: {t['text'][:120]!r}")
        if r:
            print(f"      raw : {r[:150]!r}")


for task in ["go_emotions", "medical_abstracts", "newsgroups20"]:
    analyze(task, n_samples=80)
