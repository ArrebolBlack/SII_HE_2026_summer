"""V25 final 配置 4-run 验证（与 v14_v2_1_4runs.md 数据对比）"""
import sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import solution
from tools.run_all import evaluate_task


class A:
    workers = 20
    max_prompt_tokens = 2048


solution.MyHarness._hierarchical_enabled = True
# 确保 V25 启用
solution.MyHarness._centroid_prior_enabled = True
# 其他默认禁用
solution.MyHarness._centroid_arbitrate_enabled = False
solution.MyHarness._compositional_stage2 = False
solution.MyHarness._hier_centroid_supplement = False
solution.MyHarness._synthetic_demo_enabled = False
solution.MyHarness._stage2_prototype_demos = False

# 关键低分/中分任务 4-run
TASKS = ["go_emotions", "newsgroups20", "banking77", "banking77_mixed"]
N_RUNS = 4

print("=== V25 final config 4-run ===")
results = {}
for task in TASKS:
    train_p = ROOT / f"data/sample/{task}/train.jsonl"
    test_p = ROOT / f"data/sample/{task}/test.jsonl"
    accs = []
    for run in range(N_RUNS):
        time.sleep(1)
        r = evaluate_task(task, train_p, test_p, A(), run)
        accs.append(r['accuracy'])
        print(f"  {task:>22}  run{run+1} acc={r['accuracy']:5.1f}%  time={r['elapsed']:.0f}s")
    results[task] = accs

print(f"\nSUMMARY:")
print(f"{'task':>22} {'avg':>9} {'min':>7} {'max':>7} {'V14+V17+V22 (prev)':>20}")
prev = {"go_emotions": 31.6, "newsgroups20": 55.8, "banking77": 82.2, "banking77_mixed": 80.0}
for task in TASKS:
    a = results[task]
    avg = sum(a)/N_RUNS
    print(f"{task:>22} {avg:>8.1f}% {min(a):>6.1f}% {max(a):>6.1f}%  {prev[task]:>10.1f}%  Δ={avg-prev[task]:+.2f}")
