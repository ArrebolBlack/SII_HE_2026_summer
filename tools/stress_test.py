"""
压测 DashScope qwen3-8b 单 API key 的并发上限。

策略：固定 50 条短请求，从 [10, 20, 40, 80, 120] 并发档位逐档跑，
统计成功率、平均延迟、p95、总耗时，找出 throughput 不再增长的档位。
"""
import sys, os, time, statistics
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm_client import call_llm

PROMPT = [{"role": "user", "content": "Reply with the single word 'ok'."}]
N = 50  # 每档请求总数


def one_req(_):
    t0 = time.time()
    try:
        r = call_llm(PROMPT, retries=3)  # 带重试，模拟真实使用
        return time.time() - t0, len(r), None
    except Exception as e:
        return time.time() - t0, 0, type(e).__name__ + ": " + str(e)[:80]


def bench(concurrency: int):
    print(f"\n[concurrency={concurrency}] launching {N} requests...")
    t0 = time.time()
    latencies, errors = [], []
    with ThreadPoolExecutor(max_workers=concurrency) as ex:
        futures = [ex.submit(one_req, i) for i in range(N)]
        for f in as_completed(futures):
            lat, _, err = f.result()
            latencies.append(lat)
            if err:
                errors.append(err)
    total = time.time() - t0
    ok = N - len(errors)
    rps = ok / total if total else 0
    p95 = sorted(latencies)[int(len(latencies) * 0.95) - 1] if latencies else 0
    print(f"  total={total:.1f}s  ok={ok}/{N} ({ok/N*100:.0f}%)  rps={rps:.1f}  "
          f"avg={statistics.mean(latencies):.2f}s  p95={p95:.2f}s")
    if errors:
        from collections import Counter
        c = Counter(e.split(":")[0] for e in errors)
        print(f"  errors top: {dict(c.most_common(3))}")
    return {"concurrency": concurrency, "total": total, "ok": ok, "rps": rps,
            "avg_lat": statistics.mean(latencies), "p95": p95, "errors": len(errors)}


def main():
    levels = [10, 20, 40, 80, 120]
    results = []
    for c in levels:
        r = bench(c)
        results.append(r)
        # 如果错误率 > 30%，停掉，再加并发只会更糟
        if r["errors"] / N > 0.3:
            print(f"\n[stopped] error rate > 30% at concurrency={c}")
            break
        time.sleep(2)  # 避免连续打满
    print("\n" + "=" * 70)
    print(f"{'concurrency':>12} {'rps':>8} {'avg_lat':>10} {'p95':>10} {'errors':>8}")
    for r in results:
        print(f"{r['concurrency']:>12} {r['rps']:>8.1f} {r['avg_lat']:>10.2f} "
              f"{r['p95']:>10.2f} {r['errors']:>8}")


if __name__ == "__main__":
    main()
