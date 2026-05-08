"""
检索失败诊断工具：

对 banking77 V3 跑全 200 条 test，对每条记录：
  - 真实标签的所有训练样本在完整相似度排序里的最高 rank
  - V3 装入 prompt 的 demo 数（实测）
  - 真实标签 demo 是否进入 prompt

错误样本按"真实标签 demo 是否在 prompt"分组聚合，回答：
  H1/H2: 错误是因为真实标签 demo 被相似度甩出 prompt（检索/数据问题）
  H3:    错误是因为 demo 在 prompt 里 LLM 仍然判错（推理问题）
"""
import sys
import re
import json
import time
import random
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from llm_client import (
    call_llm as _raw_call_llm,
    count_tokens, count_messages_tokens,
)
from solution import MyHarness


def call_llm_with_backoff(messages, max_retry=6):
    from openai import RateLimitError
    last_err = None
    for attempt in range(max_retry):
        try:
            return _raw_call_llm(messages, retries=0)
        except RateLimitError as e:
            last_err = e
            time.sleep(min(8.0, 0.5 * (2 ** attempt)) + random.random() * 0.5)
    raise last_err


# 把 harness 的 call_llm 替换为带退避版本
call_llm = call_llm_with_backoff


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def count_demos_in_prompt(user_msg_text: str) -> int:
    """user message 里 'Label:' 总出现次数 - 1（tail 占 1）"""
    return max(0, user_msg_text.count("\nLabel:") - 1)


def diagnose(name="banking77"):
    train = load_jsonl(ROOT / f"data/sample/{name}/train.jsonl")
    test = load_jsonl(ROOT / f"data/sample/{name}/test.jsonl")

    h = MyHarness(call_llm, count_tokens, count_messages_tokens, 2048)
    for it in train:
        h.update(it["text"], it["label"])
    h._build_index()

    # 训练样本 idx 按标签索引
    label_to_train_idx = defaultdict(list)
    for i, (_, lbl) in enumerate(h.memory):
        label_to_train_idx[lbl].append(i)

    def run_one(arg):
        i, item = arg
        true = item["label"]
        # 完整相似度排序
        full = h._retrieve_topk(item["text"], k=len(h.memory))
        rank_of = {idx: r for r, (idx, _) in enumerate(full, start=1)}
        sim_of = {idx: sim for idx, sim in full}
        # 真实标签训练样本的 rank 与相似度
        true_train_idx = label_to_train_idx.get(true, [])
        true_ranks = sorted(rank_of[i] for i in true_train_idx if i in rank_of)
        true_sims = sorted((sim_of[i] for i in true_train_idx if i in sim_of), reverse=True)
        # V3 实际装入 prompt 的 demo 数（通过 prompt 文本反推）
        msgs = h._build_messages(item["text"])
        n_demos = count_demos_in_prompt(msgs[1]["content"])
        # 真实预测
        raw = h.call_llm(msgs)
        pred = h._postprocess(raw)
        return {
            "i": i, "true": true, "pred": pred, "raw": (raw or "")[:60],
            "true_ranks": true_ranks,
            "true_top_sim": true_sims[0] if true_sims else None,
            "top_other_sim": next((sim for idx, sim in full
                                   if h.memory[idx][1] != true), None),
            "n_demos_in_prompt": n_demos,
            "n_train_for_true": len(true_train_idx),
        }

    results = [None] * len(test)
    with ThreadPoolExecutor(max_workers=20) as ex:
        futs = {ex.submit(run_one, (i, it)): i for i, it in enumerate(test)}
        for f in as_completed(futs):
            r = f.result()
            results[r["i"]] = r

    # ==== 聚合 ====
    n_total = len(results)
    n_correct = sum(1 for r in results if r["pred"] == r["true"])
    n_error = n_total - n_correct
    n_demos_avg = sum(r["n_demos_in_prompt"] for r in results) / n_total

    print(f"\n=== {name} V3 diagnosis ===")
    print(f"Total: {n_total} | Correct: {n_correct} ({n_correct/n_total*100:.1f}%) | "
          f"Error: {n_error}")
    print(f"Average demos packed in prompt: {n_demos_avg:.1f}")

    err = [r for r in results if r["pred"] != r["true"]]
    bucket = Counter()
    for r in err:
        n_demos = r["n_demos_in_prompt"]
        if not r["true_ranks"]:
            bucket["no_train_for_true"] += 1
            continue
        best_rank = r["true_ranks"][0]
        if best_rank <= n_demos:
            bucket[f"true_demo_in_prompt"] += 1
        elif best_rank <= n_demos + 20:
            bucket[f"true_demo_just_outside (rank {n_demos+1}~{n_demos+20})"] += 1
        elif best_rank <= 100:
            bucket[f"true_demo_far_outside (rank {n_demos+21}~100)"] += 1
        else:
            bucket["true_demo_very_far (rank >100)"] += 1

    print(f"\nFor ERRORS (n={n_error}), where is the TRUE label's best demo?")
    for k, v in sorted(bucket.items(), key=lambda x: -x[1]):
        print(f"  {k}: {v} ({v/n_error*100:.1f}%)")

    # 错样本里 LLM 输出是否合法标签
    pred_valid = sum(1 for r in err if r["pred"] in h._labels)
    print(f"\nLLM output sanity in errors:")
    print(f"  pred is a valid label: {pred_valid}/{n_error} ({pred_valid/n_error*100:.1f}%)")

    # 错样本中：真实标签 best sim vs top-other-sim 的差距分布
    sim_gap_buckets = Counter()
    for r in err:
        if r["true_top_sim"] is None or r["top_other_sim"] is None:
            continue
        gap = r["top_other_sim"] - r["true_top_sim"]
        if gap < 0.05:
            sim_gap_buckets["close <0.05 (true label is near-top)"] += 1
        elif gap < 0.2:
            sim_gap_buckets["medium 0.05-0.2"] += 1
        elif gap < 0.5:
            sim_gap_buckets["wide 0.2-0.5"] += 1
        else:
            sim_gap_buckets["very wide >0.5 (true label barely matches)"] += 1
    print(f"\nSim gap (top-other - true-best) in errors:")
    for k, v in sorted(sim_gap_buckets.items(), key=lambda x: -x[1]):
        print(f"  {k}: {v} ({v/n_error*100:.1f}%)")

    # 抽样几个错例看清细节
    print(f"\nSample errors (5):")
    for r in err[:5]:
        in_prompt = r["true_ranks"] and r["true_ranks"][0] <= r["n_demos_in_prompt"]
        flag = "[IN_PROMPT]" if in_prompt else "[OUTSIDE]"
        print(f"  {flag} true={r['true']!r} pred={r['pred']!r} raw={r['raw']!r}")
        print(f"      true_ranks={r['true_ranks'][:3]}, n_demos={r['n_demos_in_prompt']}, "
              f"top_other_sim={r['top_other_sim']:.3f if r['top_other_sim'] else 0:.3f} "
              f"vs true_top_sim={r['true_top_sim']:.3f if r['true_top_sim'] else 0:.3f}")


if __name__ == "__main__":
    diagnose("banking77")
