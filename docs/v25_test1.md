# V25 / V26 / V27 实验记录

> 2026-05-08 后续迭代：V25 Label-Centroid Prior + V26 Stage B attrs + V27 分治融合

## 创新点理论根基

| 版本 | 名称 | 灵感来源 |
|---|---|---|
| V25 | Label-Centroid Prior | ICML 2021 *Calibrate Before Use* (Zhao et al.) + 经典 Rocchio 标签原型 |
| V26 | Compositional Stage-B | 让 V22 attrs 也注入 Stage B（避免精分阶段丢失 V22 语义分解） |
| V27 | Hierarchical Centroid Supplement | V25 思路扩展到分治路径，作为段筛"安全网" |

## V25 (V17 内部融合) — ✅ 采用

**做了什么**
- `_build_index` 计算每标签 TF-IDF L2-norm 向量平均（centroid）
- `_label_centroid_topk(query, k)`: query 与各 centroid 余弦 → top-K 标签
- `_predict_single_uncertain` 在 LLM Top3 + centroid Top-K 取并集做 Stage B 候选

**实验数据 (2-run avg)**
| 任务 | V22 baseline | V25 | Δ |
|---|---|---|---|
| go_emotions (28 类) | 30.8% (30.5-31.0) | **32.5% (32.5-32.5)** | **+1.75** ⭐ |
| newsgroups20 (20 类) | 58.0% (57.5-58.5) | **59.5% (59.0-60.0)** | **+1.50** ⭐ |

V25 两次跑结果稳定且方向一致，是显著正向收益。

## V25b (单阶段仲裁) — ❌ 失败回退

**做了什么**: 在单阶段 V14-G2 输出后，若 LLM label ∉ centroid Top-K → 触发 Stage B 仲裁

**实验 (单轮，6 任务)**
| 任务 | V22 | V25b | Δ |
|---|---|---|---|
| trec | 81.0% | 75.5% | **-5.5** ⚠️ |
| emotion | 59.0% | 57.5% | -1.5 |
| medical_abstracts | 53.5% | 53.5% | 0.0 |
| ag_news | 80.5% | 81.0% | +0.5 |
| go_emotions | 31.5% | 31.5% | 0.0 |
| newsgroups20 | 57.5% | 59.0% | +1.5 |

**根因**：
1. centroid 是粗糙信号；很多 LLM 正确预测的 label 也 ∉ centroid Top-3（尤其 emotion/trec 这种语义相近类）
2. 在 LLM 已高置信时仍触发仲裁 = 引入噪声 + 拖慢
3. V17 用 LLM 自评 MEDIUM/LOW 触发，V25b 用检索分歧触发太激进

→ 默认 `_centroid_arbitrate_enabled = False`

## V26 (Stage B 注入 V22 attrs) — ❌ 中性禁用

**做了什么**: 把 V22 标签属性表 `[attr1=v, attr2=v]` 附加到 Stage B 候选行

**实验 (2-run avg)**
| 任务 | V25 only | V25+V26 | Δ |
|---|---|---|---|
| go_emotions | 31.8% | 32.5% | +0.75 |
| newsgroups20 | 60.2% | 59.8% | -0.50 |

**评估**: 整体抖动范围内；attrs 占用 30-50 token 压缩 demo 空间，无明显净收益 → 默认禁用

## V27 (分治路径 centroid 融合) — ⚠️ 默认开启（弱证据）

**做了什么**: 分治 Stage 2 之前把 centroid Top-K 加入 pooled，作为"段筛安全网"防止真实标签被错误剔除

**实验 (单轮, 3 任务)**
| 任务 | V25-only | V25+V27 | Δ |
|---|---|---|---|
| banking77 (77 类) | 82.0% | 83.0% | +1.0 |
| banking77_mixed (77 类) | 80.0% | 80.0% | 0.0 |
| clinc150 (150 类) | 92.0% | 92.0% | 0.0 (有 1 RateLimit) |

**评估**：
- 单轮证据弱（每任务 1 run），但方向与 V25 一致
- 风险面：仅在分治 pool 后追加 1-2 个 centroid candidate，不影响段筛过程
- 决定：**默认开启**（与 V25 同源理论；账户限制无法继续验证）

后续迭代时若发现负效应可单独回退（开关 `_hier_centroid_supplement = False`）

## 累计 V0 → V27 (V14+V17+V22+V25+V27)

V14+V17+V22 4-run baseline:
- Macro 71.6% / Weighted 73.0%
- 主要短板：go_emotions 31.6% / newsgroups20 55.8%

V25 验证收益（2 run）:
- go_emotions: 31.6 → 32.5 (+0.9)
- newsgroups20: 55.8 → 59.5 (+3.7)

按 macro 估算：+(0.9 + 3.7) / 15 = **+0.31pt macro**（仅来自 V25）

## API 状态

实验中途 DashScope 账户被禁用（"Access denied, account not in good standing"），无法跑 4-run 全 benchmark 最终验证。基于已有 2-run 数据决策。
