"""
run_all.py — 多任务评测器

扫 data/sample/<dataset>/{train,test}.jsonl，对每个数据集实例化 MyHarness，
灌训练，并发 predict，统计每任务和全局指标。

特点
----
- 沿用 run.py::make_controlled_llm 的 token 预算控制（与评分系统一致）
- 默认串行多任务（API 单账户 12 RPS 是天花板，并行任务无收益）
- 任务内 ThreadPoolExecutor 默认 20 并发
- 支持 --runs N 多轮均值，与 run.py 行为一致
- 输出 per-task accuracy / token 用量 / top-confusion / 全局加权均值
- 可选 --report path 写 Markdown 报告

用法
----
  python tools/run_all.py                            # 跑所有 sample 任务，单轮
  python tools/run_all.py --runs 4                   # 4 轮均值（与正式评测一致）
  python tools/run_all.py --tasks banking77,trec     # 仅指定任务
  python tools/run_all.py --workers 20               # 调并发
  python tools/run_all.py --report report.md         # 写 Markdown 报告
"""
import argparse
import json
import sys
import time
import threading
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from llm_client import (
    call_llm as _raw_call_llm,
    count_tokens,
    count_messages_tokens,
    truncate_to_tokens,
)
from solution import MyHarness

SAMPLE_DIR = ROOT / "data" / "sample"


def make_controlled_llm(max_prompt_tokens: int, tracker: dict, lock: threading.Lock):
    """与 run.py 一致的预算控制 LLM 包装；额外加限流指数退避。"""
    from openai import RateLimitError
    import random

    def _call(messages):
        prompt_text = " ".join(m.get("content", "") for m in messages)
        n = count_tokens(prompt_text)
        truncated = 0
        if n > max_prompt_tokens:
            messages = list(messages)
            excess = n - max_prompt_tokens
            truncated = excess
            for i in range(len(messages) - 1, -1, -1):
                if excess <= 0:
                    break
                content = messages[i].get("content", "")
                msg_tokens = count_tokens(content)
                if msg_tokens <= excess:
                    messages[i] = {**messages[i], "content": ""}
                    excess -= msg_tokens
                else:
                    messages[i] = {**messages[i],
                                   "content": truncate_to_tokens(content, msg_tokens - excess)}
                    excess = 0
            n = count_tokens(" ".join(m.get("content", "") for m in messages))
        # 限流退避：最多 6 次（0.5/1/2/4/8s + 随机抖动）
        last_err = None
        for attempt in range(6):
            try:
                resp = _raw_call_llm(messages, retries=0)
                break
            except RateLimitError as e:
                last_err = e
                if attempt == 5:
                    raise
                time.sleep(min(8.0, 0.5 * (2 ** attempt)) + random.random() * 0.5)
        with lock:
            tracker["prompt"] += n
            tracker["completion"] += count_tokens(resp)
            tracker["truncated_calls"] += 1 if truncated > 0 else 0
            tracker["truncated_tokens"] += truncated
        return resp
    return _call


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def evaluate_task(name, train_path, test_path, args, run_idx):
    train = load_jsonl(train_path)
    test = load_jsonl(test_path)
    tracker = {"prompt": 0, "completion": 0, "truncated_calls": 0, "truncated_tokens": 0}
    lock = threading.Lock()
    llm = make_controlled_llm(args.max_prompt_tokens, tracker, lock)
    harness = MyHarness(llm, count_tokens, count_messages_tokens, args.max_prompt_tokens)

    for item in train:
        harness.update(item["text"], item["label"])

    predictions = [None] * len(test)
    errors = []
    t0 = time.time()

    def _one(arg):
        idx, item = arg
        try:
            pred = harness.predict(item["text"])
            return idx, (pred or "").strip(), None
        except Exception as e:
            return idx, "", f"{type(e).__name__}: {str(e)[:160]}"

    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futures = [ex.submit(_one, (i, item)) for i, item in enumerate(test)]
        for fut in as_completed(futures):
            idx, pred, err = fut.result()
            predictions[idx] = pred
            if err:
                errors.append((idx, err))

    elapsed = time.time() - t0
    correct = sum(1 for it, p in zip(test, predictions) if p == it["label"])
    acc = correct / len(test) * 100

    # 错误标签混淆 top-5
    confusions = Counter()
    for it, p in zip(test, predictions):
        if p != it["label"]:
            confusions[(it["label"], p)] += 1

    # 错误样本前 3 条（用于人工 sanity）
    err_samples = []
    for it, p in zip(test, predictions):
        if p != it["label"] and len(err_samples) < 3:
            err_samples.append({
                "text": it["text"][:120] + ("..." if len(it["text"]) > 120 else ""),
                "true": it["label"],
                "pred": p,
            })

    # 对前几个异常打印详细信息，帮助调试
    if errors:
        print(f"    [{name}] {len(errors)} exceptions, samples:")
        for idx, msg in errors[:3]:
            print(f"      #{idx}: {msg[:200]}")

    return {
        "task": name,
        "run": run_idx,
        "accuracy": acc,
        "correct": correct,
        "total": len(test),
        "n_train": len(train),
        "elapsed": elapsed,
        "tokens": dict(tracker),
        "n_exceptions": len(errors),
        "confusions_top5": confusions.most_common(5),
        "err_samples": err_samples,
    }


def write_markdown(report_path, results, args):
    by_task = defaultdict(list)
    for r in results:
        by_task[r["task"]].append(r)
    lines = []
    lines.append(f"# run_all.py report\n")
    lines.append(f"- runs: {args.runs}\n- workers: {args.workers}\n- max_prompt_tokens: {args.max_prompt_tokens}\n")
    lines.append("\n## Per-task summary\n")
    lines.append("| task | n_train | n_test | avg_acc | min | max | prompt_tk/req | compl_tk/req | time(s) |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for task, runs in sorted(by_task.items()):
        accs = [r["accuracy"] for r in runs]
        ela = sum(r["elapsed"] for r in runs)
        n_test = runs[0]["total"]
        n_train = runs[0]["n_train"]
        n_calls = n_test * len(runs)
        ptk = sum(r["tokens"]["prompt"] for r in runs) // max(n_calls, 1)
        ctk = sum(r["tokens"]["completion"] for r in runs) / max(n_calls, 1)
        lines.append(f"| {task} | {n_train} | {n_test} | {sum(accs)/len(accs):.1f}% | "
                     f"{min(accs):.1f}% | {max(accs):.1f}% | {ptk} | {ctk:.1f} | {ela:.0f} |")
    lines.append("\n## Top confusions per task (worst pairs)\n")
    for task, runs in sorted(by_task.items()):
        lines.append(f"\n### {task}\n")
        merged = Counter()
        for r in runs:
            for pair, n in r["confusions_top5"]:
                merged[pair] += n
        for (true, pred), n in merged.most_common(5):
            lines.append(f"- `{true}` → `{pred}` × {n}")
        lines.append("")
        lines.append("Sample mistakes:")
        for s in runs[0]["err_samples"]:
            lines.append(f"- text: `{s['text']}`")
            lines.append(f"  true=`{s['true']}` pred=`{s['pred']}`")
    Path(report_path).write_text("\n".join(lines), encoding="utf-8")
    print(f"[report] wrote {report_path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tasks", default="", help="逗号分隔，仅跑指定任务（默认全部）")
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument("--workers", type=int, default=20)
    parser.add_argument("--max-prompt-tokens", type=int, default=2048)
    parser.add_argument("--report", default=None, help="输出 Markdown 报告路径")
    args = parser.parse_args()

    all_tasks = sorted(d.name for d in SAMPLE_DIR.iterdir() if d.is_dir())
    if args.tasks:
        all_tasks = [t.strip() for t in args.tasks.split(",") if t.strip()]

    print(f"Tasks: {len(all_tasks)} | runs: {args.runs} | workers: {args.workers} "
          f"| budget: {args.max_prompt_tokens}\n")

    overall_t0 = time.time()
    all_results = []

    for task in all_tasks:
        train_p = SAMPLE_DIR / task / "train.jsonl"
        test_p = SAMPLE_DIR / task / "test.jsonl"
        if not (train_p.exists() and test_p.exists()):
            print(f"  [SKIP] {task}: missing train/test")
            continue
        accs = []
        for run_idx in range(args.runs):
            r = evaluate_task(task, train_p, test_p, args, run_idx)
            accs.append(r["accuracy"])
            all_results.append(r)
        n_test = all_results[-1]["total"]
        n_train = all_results[-1]["n_train"]
        n_calls = n_test * args.runs
        token_p = sum(r["tokens"]["prompt"] for r in all_results[-args.runs:])
        token_c = sum(r["tokens"]["completion"] for r in all_results[-args.runs:])
        elapsed = sum(r["elapsed"] for r in all_results[-args.runs:])
        n_trunc = sum(r["tokens"]["truncated_calls"] for r in all_results[-args.runs:])
        n_exc = sum(r["n_exceptions"] for r in all_results[-args.runs:])
        avg = sum(accs) / len(accs)
        suffix = f" [{n_trunc} truncated]" if n_trunc else ""
        suffix += f" [{n_exc} exc]" if n_exc else ""
        print(f"  {task:>22}  acc={avg:5.1f}%  (min={min(accs):.0f} max={max(accs):.0f})  "
              f"train={n_train:>4}  test={n_test:>4}  "
              f"ptk/req={token_p//max(n_calls,1):>4}  "
              f"ctk/req={token_c/max(n_calls,1):>4.1f}  "
              f"time={elapsed:>4.0f}s{suffix}")

    overall_elapsed = time.time() - overall_t0
    print()
    print("=" * 80)

    by_task = defaultdict(list)
    for r in all_results:
        by_task[r["task"]].append(r)
    if not by_task:
        print("[EMPTY] no tasks evaluated")
        return

    macro = sum(sum(r["accuracy"] for r in v) / len(v) for v in by_task.values()) / len(by_task)

    total_correct = 0
    total_count = 0
    for task, runs in by_task.items():
        for r in runs:
            total_correct += r["correct"]
            total_count += r["total"]
    weighted = total_correct / total_count * 100 if total_count else 0

    print(f"Macro-avg accuracy:    {macro:.2f}%  (各任务先取均值再简单平均)")
    print(f"Weighted-avg accuracy: {weighted:.2f}%  (按 test 大小加权)")
    print(f"Total elapsed: {overall_elapsed:.1f}s ({overall_elapsed/60:.1f}min)")

    if args.report:
        write_markdown(args.report, all_results, args)


if __name__ == "__main__":
    main()
