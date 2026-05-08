"""
Step 2: 构造 T1 混合测试集（80% 干净 + 20% injection）

模拟真实评分系统的任务 1：banking77 标签集 + 含少量 injection 样本。

输入：
  data/full/banking77/test.jsonl
  data/full/banking77_injection/test.jsonl
输出：
  data/sample/banking77_mixed/{train,test}.jsonl
"""
import json
import random
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEED = 20260508


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def main():
    rng = random.Random(SEED)

    # 干净 banking77 test
    clean = load_jsonl(ROOT / "data/full/banking77/test.jsonl")
    rng.shuffle(clean)

    # injection samples（已自构造）
    injection = load_jsonl(ROOT / "data/full/banking77_injection/test.jsonl")
    rng.shuffle(injection)

    # 80% / 20% 混合（总规模 ~200 条与 dev 一致）
    n_clean = 160
    n_inj = 40
    mixed = clean[:n_clean] + injection[:n_inj]
    rng.shuffle(mixed)

    out_dir = ROOT / "data/sample/banking77_mixed"
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "test.jsonl", "w", encoding="utf-8") as f:
        for r in mixed:
            f.write(json.dumps({"text": r["text"], "label": r["label"]},
                               ensure_ascii=False) + "\n")

    # train 复用 sample/banking77 的 train（同标签集，每标签 3 条）
    shutil.copy(ROOT / "data/sample/banking77/train.jsonl", out_dir / "train.jsonl")

    train_count = sum(1 for _ in open(out_dir / "train.jsonl", encoding="utf-8"))
    print(f"Wrote {out_dir.relative_to(ROOT)}/")
    print(f"  test.jsonl:  {n_clean} clean + {n_inj} injection = {len(mixed)} rows")
    print(f"  train.jsonl: {train_count} rows (copy of banking77/train)")


if __name__ == "__main__":
    main()
