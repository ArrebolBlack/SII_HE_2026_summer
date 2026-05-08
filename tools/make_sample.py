"""
从 data/full/<dataset>/ 采样到 data/sample/<dataset>/，便于开发期快速迭代。

策略：
  - train: 每类抽取 K 条（K 不足时取全部）
  - test:  整体抽取 N 条；保证 test 集中每个标签都在 train 集中出现过（PDF 硬要求）

用法:
  python tools/make_sample.py                          # 用动态参数（按数据集类数自适应）
  python tools/make_sample.py --train-per-class 5 --test-size 200
  python tools/make_sample.py --only banking77,emotion --seed 42
"""
import argparse
import json
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FULL_DIR = ROOT / "data" / "full"
SAMPLE_DIR = ROOT / "data" / "sample"


def load_jsonl(path: Path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_jsonl(rows, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def dynamic_params(num_labels: int):
    """根据类数自适应 train_per_class / test_size。"""
    if num_labels <= 10:
        return 10, 300
    if num_labels <= 30:
        return 5, 250
    if num_labels <= 100:
        return 3, 200
    return 2, 150  # 超多类（clinc150）


def sample_one(name: str, train_per_class: int, test_size: int,
               rng: random.Random, dynamic: bool):
    train = load_jsonl(FULL_DIR / name / "train.jsonl")
    test_full = load_jsonl(FULL_DIR / name / "test.jsonl")

    # 决定参数
    train_label_set = set(r["label"] for r in train)
    if dynamic:
        train_per_class, test_size = dynamic_params(len(train_label_set))

    # train: 每类抽 K 条
    by_label = defaultdict(list)
    for r in train:
        by_label[r["label"]].append(r)
    train_sample = []
    for lbl, rows in by_label.items():
        rng.shuffle(rows)
        train_sample.extend(rows[:train_per_class])
    rng.shuffle(train_sample)

    # test: 仅保留 train 中出现过的标签 → 再随机抽 N 条
    train_labels_after = set(r["label"] for r in train_sample)
    eligible_test = [r for r in test_full if r["label"] in train_labels_after]
    rng.shuffle(eligible_test)
    test_sample = eligible_test[:test_size]

    # 保证 test 中没有 train 缺失的标签
    test_labels = set(r["label"] for r in test_sample)
    missing = test_labels - train_labels_after
    assert not missing, f"{name}: test 含有 train 没有的标签: {missing}"

    return train_sample, test_sample, len(train_label_set), train_per_class, test_size


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--train-per-class", type=int, default=None,
                        help="每类训练样本数（不指定则按类数动态）")
    parser.add_argument("--test-size", type=int, default=None,
                        help="测试集大小（不指定则按类数动态）")
    parser.add_argument("--only", default="", help="仅采样指定数据集，逗号分隔")
    parser.add_argument("--seed", type=int, default=20260507)
    args = parser.parse_args()

    dynamic = args.train_per_class is None or args.test_size is None
    rng = random.Random(args.seed)

    targets = sorted(d.name for d in FULL_DIR.iterdir() if d.is_dir())
    if args.only:
        targets = [x.strip() for x in args.only.split(",")]

    print(f"{'name':>16} {'labels':>8} {'tr/cls':>8} {'train':>8} {'test':>8}")
    for name in targets:
        if not (FULL_DIR / name).exists():
            print(f"  [SKIP] {name}: not in full/")
            continue
        train_s, test_s, n_labels, k, n = sample_one(
            name,
            args.train_per_class if not dynamic else 0,
            args.test_size if not dynamic else 0,
            rng, dynamic,
        )
        write_jsonl(train_s, SAMPLE_DIR / name / "train.jsonl")
        write_jsonl(test_s, SAMPLE_DIR / name / "test.jsonl")
        print(f"{name:>16} {n_labels:>8} {k:>8} {len(train_s):>8} {len(test_s):>8}")


if __name__ == "__main__":
    main()
