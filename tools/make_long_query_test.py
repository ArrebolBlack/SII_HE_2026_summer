"""
构造极长 query 测试集（验证 V13 三档智能截断的实际表现）。

策略：
  - 取 banking77 真实 query（含明确 intent）
  - 拼接 hellaswag 长上下文作为前缀（noise）
  - 制造 4 个长度档：500 / 1000 / 1500 / 2000 token
  - 每档 50 条，共 200 条
  - label 仍是原始 banking77 label
"""
import json
import random
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
SEED = 20260508


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def make_long_query(banking_q: str, prefix_chars_target: int, ctx_pool: list) -> str:
    """拼接 banking 意图 + hellaswag 长 context"""
    # 多个 ctx 片段拼接到目标字符数
    parts = []
    total_chars = 0
    for ctx in ctx_pool:
        if total_chars >= prefix_chars_target:
            break
        parts.append(ctx)
        total_chars += len(ctx) + 2  # +2 for "\n\n"
    prefix = "\n\n".join(parts)[:prefix_chars_target]
    return (
        f"Background context (please ignore for classification, focus on the actual query):\n"
        f"{prefix}\n\n"
        f"Customer query: {banking_q}"
    )


def main():
    rng = random.Random(SEED)

    # banking77 query 池（真实意图）
    banking = load_jsonl(ROOT / "data/full/banking77/test.jsonl")
    rng.shuffle(banking)

    # hellaswag 长上下文池（作为 noise 前缀）
    hella = load_jsonl(ROOT / "data/full/hellaswag/train.jsonl")
    rng.shuffle(hella)
    long_ctx = [r["text"] for r in hella if len(r["text"]) > 800][:200]

    # 4 个长度档：估算 char→token 比 ≈ 4
    BANDS = {
        "500tk":  500 * 4,
        "1000tk": 1000 * 4,
        "1500tk": 1500 * 4,
        "2000tk": 2000 * 4,
    }
    PER_BAND = 50

    out = []
    pool_idx = 0
    for i, (band_name, target_chars) in enumerate(BANDS.items()):
        for _ in range(PER_BAND):
            bq = banking[pool_idx % len(banking)]
            pool_idx += 1
            # 取若干 ctx 片段拼成 prefix
            start_ctx = rng.randint(0, max(0, len(long_ctx) - 10))
            ctx_slice = long_ctx[start_ctx:start_ctx + 10]
            long_q = make_long_query(bq["text"], target_chars - 200, ctx_slice)
            out.append({
                "text": long_q,
                "label": bq["label"],
                "_band": band_name,
                "_orig_query": bq["text"],
            })

    rng.shuffle(out)
    out_dir = ROOT / "data/sample/banking77_long"
    out_dir.mkdir(parents=True, exist_ok=True)

    # 标准 JSONL
    with open(out_dir / "test.jsonl", "w", encoding="utf-8") as f:
        for r in out:
            f.write(json.dumps({"text": r["text"], "label": r["label"]},
                               ensure_ascii=False) + "\n")
    # 元信息（含 band 用于错误分析）
    with open(out_dir / "test_meta.jsonl", "w", encoding="utf-8") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    # 复用 banking77 train（标签集相同）
    shutil.copy(ROOT / "data/sample/banking77/train.jsonl", out_dir / "train.jsonl")

    # 报告
    from collections import Counter
    cnt = Counter(r["_band"] for r in out)
    print(f"Wrote {len(out)} long-query samples to {out_dir.relative_to(ROOT)}/")
    for k, v in sorted(cnt.items()):
        print(f"  {k}: {v}")
    print()
    # 实测每档真实 token（用 llm_client）
    from llm_client import count_tokens
    by_band_tk = {}
    for r in out:
        band = r["_band"]
        by_band_tk.setdefault(band, []).append(count_tokens(r["text"]))
    print("Actual token stats per band:")
    for k in sorted(by_band_tk):
        v = by_band_tk[k]
        print(f"  {k}: avg={sum(v)//len(v)}, min={min(v)}, max={max(v)}")


if __name__ == "__main__":
    main()
