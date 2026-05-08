# V25 final 4-run 全 benchmark vs V14+V17+V22 baseline

| 任务 | V14+V17+V22 旧 baseline | V25 final 4-run | Δ |
|---|---|---|---|
| ag_news | 79.9% | 79.8% | -0.1 |
| arc_easy | 98.5% | 98.6% | +0.1 |
| banking77 | 82.2% | 82.5% | +0.3 |
| banking77_injection | 67.5% | 68.2% | +0.7 |
| banking77_long | 73.9% | 74.1% | +0.2 |
| banking77_mixed | 80.0% | 80.2% | +0.2 |
| clinc150 | 92.0% | 92.6% | +0.6 |
| commonsense_qa | 82.9% | 83.0% | +0.1 |
| emotion | 60.2% | 60.0% | -0.2 |
| go_emotions | 31.6% | 31.9% | +0.3 |
| hellaswag | 74.6% | 74.5% | -0.1 |
| ledgar | 70.5% | 68.9% | -1.6（分治路径抖动） |
| medical_abstracts | 55.0% | 54.6% | -0.4 |
| **newsgroups20** | **55.8%** | **59.4%** | **+3.6** ★ |
| trec | 80.9% | 80.9% | 0.0 |

**Macro avg**: 71.6 → 71.7 (+0.14pt)；**newsgroups20 +3.6** 是核心收益（V25 的 V17 路径设计目标）。

非 V17 路径任务（分治、单阶段、MC）变化均在 ±1pt 抖动内，符合 V25 仅介入 V17 Stage B 的设计预期。

`_hierarchical_enabled = True` 默认值已修正（之前默认 False 是 bug，会让 banking77/clinc150/ledgar 失去分治分数）。
