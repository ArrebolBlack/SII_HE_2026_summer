"""
拉取 Tier 1 数据集，统一转换为 {text, label} JSONL 格式。

输出路径：data/full/<dataset>/{train,test}.jsonl
所有数据集字段统一为：
  - text:  str  (待分类的自然语言文本)
  - label: str  (标签字符串，predict 必须 exact-match)

可指定 --only <name1>,<name2> 仅拉取部分数据集。
"""
import argparse
import json
import os
import sys
from pathlib import Path

# 强制走 hf-mirror（国内直连可达），避免被代理劫持
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
# 不读环境代理，确保走直连
os.environ.setdefault("NO_PROXY", "hf-mirror.com,huggingface.co,*.aliyuncs.com")

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data" / "full"


def write_jsonl(rows, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"  -> {path.relative_to(ROOT)} ({len(rows)} rows)")


def save_split(name, train_rows, test_rows):
    out = DATA_DIR / name
    write_jsonl(train_rows, out / "train.jsonl")
    write_jsonl(test_rows, out / "test.jsonl")


# ============================================================
# 各数据集适配函数：返回 (train_rows, test_rows)
# 每行是 {"text": ..., "label": ...}
# ============================================================

def fetch_banking77():
    """legacy-datasets/banking77 或 SetFit/banking77 — 客服意图分类，77 类"""
    from datasets import load_dataset
    # 优先尝试 SetFit/banking77（无脚本，parquet）
    try:
        ds = load_dataset("SetFit/banking77")
        def to_rows(split):
            return [{"text": x["text"], "label": x["label_text"]} for x in split]
        return to_rows(ds["train"]), to_rows(ds["test"])
    except Exception:
        pass
    # 退路：mteb/banking77
    ds = load_dataset("mteb/banking77")
    def to_rows(split):
        return [{"text": x["text"], "label": x["label_text"]} for x in split]
    return to_rows(ds["train"]), to_rows(ds["test"])


def fetch_clinc150():
    """clinc_oos plus 配置 — 客服意图，150+1 类（含 OOS），我们仅取 in-scope"""
    from datasets import load_dataset
    ds = load_dataset("clinc_oos", "plus")
    label_names = ds["train"].features["intent"].names
    OOS_IDX = label_names.index("oos") if "oos" in label_names else None
    def to_rows(split):
        out = []
        for x in split:
            if OOS_IDX is not None and x["intent"] == OOS_IDX:
                continue
            out.append({"text": x["text"], "label": label_names[x["intent"]]})
        return out
    return to_rows(ds["train"]), to_rows(ds["test"])


def fetch_trec():
    """SetFit/TREC-QC — 问题分类，coarse 6 类"""
    from datasets import load_dataset
    try:
        ds = load_dataset("SetFit/TREC-QC")
        def to_rows(split):
            return [{"text": x["text"], "label": x["label_coarse_text"]} for x in split]
        return to_rows(ds["train"]), to_rows(ds["test"])
    except Exception:
        pass
    # 退路：CogComp/trec
    ds = load_dataset("CogComp/trec")
    label_names = ds["train"].features["coarse_label"].names
    def to_rows(split):
        return [{"text": x["text"], "label": label_names[x["coarse_label"]]} for x in split]
    return to_rows(ds["train"]), to_rows(ds["test"])


def fetch_emotion():
    """dair-ai/emotion — 推文情感，6 类"""
    from datasets import load_dataset
    ds = load_dataset("dair-ai/emotion", "split")
    label_names = ds["train"].features["label"].names
    def to_rows(split):
        return [{"text": x["text"], "label": label_names[x["label"]]} for x in split]
    return to_rows(ds["train"]), to_rows(ds["test"])


def fetch_ag_news():
    """ag_news — 新闻主题，4 类"""
    from datasets import load_dataset
    ds = load_dataset("ag_news")
    label_names = ds["train"].features["label"].names
    def to_rows(split):
        return [{"text": x["text"], "label": label_names[x["label"]]} for x in split]
    return to_rows(ds["train"]), to_rows(ds["test"])


def fetch_go_emotions():
    """go_emotions simplified — 细粒度情感，27 类（multi-label，取首个）"""
    from datasets import load_dataset
    ds = load_dataset("go_emotions", "simplified")
    label_names = ds["train"].features["labels"].feature.names
    def to_rows(split):
        out = []
        for x in split:
            if not x["labels"]:
                continue
            out.append({"text": x["text"], "label": label_names[x["labels"][0]]})
        return out
    return to_rows(ds["train"]), to_rows(ds["test"])


def _format_mc(question, choices_text, choices_label):
    """选择题统一格式：题干 + 各选项编号"""
    body = "\n".join(f"{lab}. {ch}" for lab, ch in zip(choices_label, choices_text))
    return f"{question}\n{body}"


def fetch_commonsense_qa():
    """commonsense_qa — 5 选项常识推理，标签 A/B/C/D/E"""
    from datasets import load_dataset
    ds = load_dataset("commonsense_qa")
    def to_rows(split):
        out = []
        for x in split:
            if not x.get("answerKey"):  # validation 集有，test 集没有
                continue
            text = _format_mc(x["question"], x["choices"]["text"], x["choices"]["label"])
            out.append({"text": text, "label": x["answerKey"]})
        return out
    # commonsense_qa 的 test 没有 answer，用 validation 当 test
    return to_rows(ds["train"]), to_rows(ds["validation"])


def fetch_arc_easy():
    """ai2_arc ARC-Easy — 4 选项学科选择题"""
    from datasets import load_dataset
    ds = load_dataset("ai2_arc", "ARC-Easy")
    def to_rows(split):
        out = []
        for x in split:
            if not x.get("answerKey"):
                continue
            # ARC 选项标签可能是 A/B/C/D 或 1/2/3/4，统一成 A/B/C/D
            labels = x["choices"]["label"]
            ans = x["answerKey"]
            if labels and labels[0] in "1234":  # 数字标签
                mapping = {"1": "A", "2": "B", "3": "C", "4": "D", "5": "E"}
                labels = [mapping.get(l, l) for l in labels]
                ans = mapping.get(ans, ans)
            text = _format_mc(x["question"], x["choices"]["text"], labels)
            out.append({"text": text, "label": ans})
        return out
    return to_rows(ds["train"]), to_rows(ds["test"])


def fetch_hellaswag():
    """Rowan/hellaswag — 4 选项故事续写，标签 0/1/2/3 → A/B/C/D"""
    from datasets import load_dataset
    ds = load_dataset("Rowan/hellaswag")
    LETTERS = ["A", "B", "C", "D"]
    def to_rows(split):
        out = []
        for x in split:
            if not x.get("label", "").strip().isdigit() if isinstance(x.get("label"), str) else x.get("label") is None:
                continue
            ans_idx = int(x["label"])
            text = _format_mc(
                f"{x['ctx']} ...",
                x["endings"],
                LETTERS,
            )
            out.append({"text": text, "label": LETTERS[ans_idx]})
        return out
    # hellaswag test 没标签，用 validation
    return to_rows(ds["train"]), to_rows(ds["validation"])


def fetch_ledgar():
    """lex_glue/ledgar — 法律合同条款分类，100 类"""
    from datasets import load_dataset
    ds = load_dataset("coastalcph/lex_glue", "ledgar")
    label_names = ds["train"].features["label"].names
    def to_rows(split):
        return [{"text": x["text"], "label": label_names[x["label"]]} for x in split]
    return to_rows(ds["train"]), to_rows(ds["test"])


def fetch_medical_abstracts():
    """medical-abstracts-tc-corpus — 医疗摘要分类，5 类

    数据集 condition_label 字段是 int 1-5，无语义。
    根据 Schopf et al. 2022 (PatentSBERTa) 论文映射到语义化标签。
    """
    from datasets import load_dataset
    LABEL_MAP = {
        1: "neoplasms",                       # 肿瘤
        2: "digestive_system_diseases",       # 消化系统
        3: "nervous_system_diseases",         # 神经系统
        4: "cardiovascular_diseases",         # 心血管
        5: "general_pathological_conditions", # 一般病理
    }
    ds = load_dataset("TimSchopf/medical_abstracts")
    def to_rows(split):
        return [{"text": x["medical_abstract"],
                 "label": LABEL_MAP.get(x["condition_label"], str(x["condition_label"]))}
                for x in split if x["medical_abstract"]]
    return to_rows(ds["train"]), to_rows(ds["test"])


def fetch_20newsgroups():
    """SetFit/20_newsgroups — 长文新闻分类，20 类"""
    from datasets import load_dataset
    ds = load_dataset("SetFit/20_newsgroups")
    def to_rows(split):
        return [{"text": x["text"], "label": x["label_text"]} for x in split if x["text"]]
    return to_rows(ds["train"]), to_rows(ds["test"])


REGISTRY = {
    "banking77":      fetch_banking77,
    "clinc150":       fetch_clinc150,
    "trec":           fetch_trec,
    "emotion":        fetch_emotion,
    "ag_news":        fetch_ag_news,
    "go_emotions":    fetch_go_emotions,
    "commonsense_qa": fetch_commonsense_qa,
    "arc_easy":       fetch_arc_easy,
    "hellaswag":      fetch_hellaswag,
    # benchmark v2 OOD 扩展
    "ledgar":             fetch_ledgar,
    "medical_abstracts":  fetch_medical_abstracts,
    "newsgroups20":       fetch_20newsgroups,
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", default="", help="仅拉取指定数据集，逗号分隔")
    args = parser.parse_args()

    targets = list(REGISTRY) if not args.only else [x.strip() for x in args.only.split(",")]
    summary = []
    for name in targets:
        if name not in REGISTRY:
            print(f"[SKIP] unknown dataset: {name}")
            continue
        print(f"\n=== {name} ===")
        try:
            train_rows, test_rows = REGISTRY[name]()
            save_split(name, train_rows, test_rows)
            tr_labels = set(r["label"] for r in train_rows)
            te_labels = set(r["label"] for r in test_rows)
            missing = te_labels - tr_labels
            note = "OK" if not missing else f"WARNING: test has {len(missing)} labels not in train"
            summary.append((name, len(train_rows), len(test_rows), len(tr_labels), note))
            print(f"  train={len(train_rows)} test={len(test_rows)} labels={len(tr_labels)} ({note})")
        except Exception as e:
            print(f"  [FAIL] {type(e).__name__}: {e}")
            summary.append((name, 0, 0, 0, f"FAIL: {type(e).__name__}"))

    print("\n" + "=" * 70)
    print(f"{'name':>16} {'train':>8} {'test':>8} {'labels':>8}  note")
    for n, tr, te, lb, note in summary:
        print(f"{n:>16} {tr:>8} {te:>8} {lb:>8}  {note}")


if __name__ == "__main__":
    main()
