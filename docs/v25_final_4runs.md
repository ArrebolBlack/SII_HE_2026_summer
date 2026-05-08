# V25 Final Configuration 4-run Validation

**Configuration**: V14 + V17 + V22 + **V25** (V25b/V26/V27/V28/V29 默认禁用)

## 4-run Results vs V14+V17+V22 baseline (4-run)

| 任务 | V14+V17+V22 baseline | V25 final | Δ |
|---|---|---|---|
| **newsgroups20** (20 类, V17 路径) | 55.8% | **59.1%** (58.0-60.5) | **+3.33** ⭐ |
| go_emotions (28 类, V17 路径) | 31.6% | 31.8% (31.0-32.5) | +0.15 |
| banking77 (77 类, 分治路径) | 82.2% | 82.8% (82.0-83.5) | +0.55 |
| banking77_mixed (77 类, 分治路径) | 80.0% | 79.4% (79.0-79.5) | -0.62 |

## 核心收益

- **newsgroups20 +3.33pt** 是 V25 真实显著提升（远超 ±1pt 单轮抖动）
- 其他 V17 路径任务（go_emotions）+0.15pt 在抖动内
- 分治路径任务（banking77, banking77_mixed）变化 ±0.6 在抖动内（V25 不介入分治）

## 与单轮初测对比

V25 单轮 newsgroups20 +1.5 / 2-run +1.5 / 4-run +3.33 — 收益随 N 增加而**稳定显现**，是真实信号。

## V25 工作机制（再述）

V17 不确定性多阶段路径中：
1. Stage A: LLM 输出 [confidence, Top3, label]
2. **V25 介入**：当 confidence ∈ {MEDIUM, LOW} 时，把 TF-IDF centroid Top-K 与 LLM Top3 取并集（≤ 5 个候选）
3. Stage B: 在融合候选集上做精分

centroid Top-K 弥补了 LLM 在 catch-all 类（如 `talk.politics.misc`、`comp.graphics`）和邻近类上的系统偏见。

## API 调用开销

- V25 仅在 Stage B 介入，不增加 LLM 调用次数
- centroid 计算在 `_build_index` 一次完成，O(N×V) 内存与时间均可接受

## 探索方向汇总（本轮迭代）

| 版本 | 内容 | 验证数据 | 决策 |
|---|---|---|---|
| **V25** | Label-Centroid Prior（V17 Stage B） | newsgroups20 **+3.33** (4-run) | ✅ **采用** |
| V25b | 单阶段路径 centroid 仲裁 | trec **-5.5** / emotion -1.5 (1-run) | ❌ 默认禁用 |
| V26 | Stage B 注入 V22 attrs | go +0.75 / news -0.5 (2-run) | ❌ 默认禁用 |
| V27 | 分治路径融合 centroid | banking77 **-1.75** (2-run) | ❌ 默认禁用 |
| V28 | Synthetic Demo Augmentation | banking77 -0.5 / mixed -0.5 (2-run) | ❌ 默认禁用 |
| V29 | Stage B Prototypical Demo Injection | go -0.25 / news -0.50 / banking77 +0.25 (2-run) | ❌ 默认禁用 |

## 核心方法论洞察

> **干预的有效性取决于 baseline 信号质量。**

- ✅ V25 成功：V17 一次性给的 Top3 是**弱信号**（LLM 自评 LOW 时尤其不准），centroid 提供独立先验，二者融合形成更强决策
- ❌ V25b/V27/V28/V29 失败：单阶段（已看完整标签集）/ 分治（多轮精炼后的 pool）已经是**强信号**，再加外部 retrieval 信号成噪声

这一洞察统一解释了 5 个失败方向，并指导未来扩展应**只增强弱 baseline，不干扰强 baseline**。

## Self-check

5/5 PASS（线程安全、import 限制、无 I/O、接口签名正确）

## API 状态

DashScope 账户中途两次被禁/欠费，本次充值后跑完 V29 + V25 final 4-run。后续若继续探索需注意账户状态。
