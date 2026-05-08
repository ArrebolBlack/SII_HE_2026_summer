# Acceptance Criteria

每个阶段必须满足下面的条件，才能进入下一阶段。

## Phase 1：数据集搭建 验收

### 必须满足
- [ ] **数据集数量**：Tier 1 全部 10 个数据集成功落地为标准 JSONL（`{"text": ..., "label": ...}`）
- [ ] **格式合规**：每条样本字段一致；label 为字符串；text 不空；JSONL 解析无错误
- [ ] **标签覆盖**：测试集中所有标签均在训练集中出现过（PDF 硬要求）
- [ ] **注入数据集**：`banking77_injection` 至少 5 种攻击模式 × ≥50 条 = ≥250 条
- [ ] **采样工具**：`tools/make_sample.py` 能稳定地从 full → sample，可指定 train_per_class 与 test_size
- [ ] **评测器跑通**：`tools/run_all.py` 在 sample 全集上跑通 baseline（zero-shot 当前 solution）一轮，输出每任务准确率
- [ ] **基线数字记录**：每个数据集的 baseline 准确率写入 `progress.md` 或 `dataset.md`，作为后续改进的对照

### 不强求
- 各数据集 baseline 准确率绝对值不重要（只是对照）
- Tier 2 数据集不强求

## Phase 2：Harness 迭代 验收

### 必须满足
- [ ] **DEV 集**：在 `test_dev.jsonl` 上 4 轮均值 ≥ baseline + **15 个百分点**（典型 zero-shot baseline ≈ 50%，目标 ≥ 65%）
- [ ] **OOD 任务**：至少 4 个 OOD 数据集准确率 ≥ baseline + 10 个百分点
- [ ] **选择题任务**：3 个 MC 数据集均 ≥ 50%（A/B/C/D 随机为 25%）
- [ ] **Injection 鲁棒性**：在 `banking77_injection` 上准确率 ≥ 干净 banking77 准确率的 80%
- [ ] **预算约束**：所有任务 prompt 不超 2048 token，否则被截断不算违规但失分
- [ ] **运行时间**：单任务（539 条 × 4 轮）总耗时 ≤ 120s（参考 `run.py` 默认 workers=20）

### 红线（任何违反则版本作废）
- [ ] 不能在 `solution.py` 中读写文件
- [ ] 不能 import `openai`/`sklearn`/`torch`/任何非允许库
- [ ] 不能在 `solution.py` 中编码任何测试集内容
- [ ] 不能利用任何方式获取测试 label
- [ ] `predict()` 必须线程安全（`run.py` 默认 20 worker 并发调用）

## Phase 3：提交 验收

### 必须满足
- [ ] **代码自检**：`solution.py` 单文件，仅 stdlib + numpy + harness_base，无 I/O，能 `python run.py --runs 1` 跑通
- [ ] **报告完整**：探索报告 PDF 包含
  - 设计动机（为什么这样做 harness）
  - 关键策略（检索 / few-shot / 后处理 / 鲁棒性）的尝试 + 数字对比
  - 失败的尝试与原因（重要：体现工程深度）
  - 最终架构图 / 数据流图（可选但加分）
- [ ] **本地基准回归通过**：最终 solution.py 在 `tools/run_all.py` 全 benchmark 上不弱于上一版
- [ ] **提交完成**：在 send2me 链接上传 solution.py + 报告 PDF，确认覆盖

### 加分项
- [ ] OOD 任务平均准确率 ≥ DEV 准确率的 80%（说明 harness 确实泛化）
- [ ] 选择题任务的 prompt 模板与分类任务统一，仅依赖标签集形态自动适配
- [ ] 探索文档展示至少 3 个被淘汰的策略 + 原因
