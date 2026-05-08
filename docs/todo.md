# Todo

> 状态标记：⬜ 未开始  🟡 进行中  ✅ 完成  ⏸ 暂停  ❌ 放弃

## Phase 0：环境与脚手架 ✅

- [x] 配置 DashScope API（llm_client.py）
- [x] 修复 trust_env=False 绕过 Clash 代理
- [x] 验证 LLM 连通性
- [x] 阅读 PDF + 代码，写 CLAUDE.md
- [x] 写 goal/todo/progress/acceptance.md

## Phase 1：数据集搭建（约 6-8h）

### 1.1 工具与依赖
- [ ] 安装 `datasets`（HuggingFace），如失败切换 hf-mirror
- [ ] 验证镜像下载（先拉一个小数据集如 emotion 试水）

### 1.2 数据获取与适配（每个数据集：下载 → 转标准 JSONL `{text,label}` → 写 dataset.md）
- [ ] banking77 完整版（已有 dev 划分，作 baseline 对照）
- [ ] CLINC150（in-scope subset，过滤 OOS）
- [ ] TREC（fine label）
- [ ] emotion (dair-ai/emotion)
- [ ] AG News
- [ ] GoEmotions（multi-label → 取首个或最强标签）
- [ ] CommonsenseQA（拼装 question + choices → text，answer letter → label）
- [ ] ARC-Easy
- [ ] HellaSwag
- [ ] **Tier 2** 视时间加：SST-2 / MASSIVE-en / 20Newsgroups / MMLU subset

### 1.3 Prompt Injection 测试集构造
- [ ] 实现 `tools/make_injection.py`：5 种攻击模式 × 100 条 banking77 样本
- [ ] 输出到 `data/full/banking77_injection/`

### 1.4 采样工具
- [ ] 实现 `tools/make_sample.py`：从 full 抽 train/test 子集（保证每标签 ≥ 3 条训练样本）
- [ ] 生成 `data/sample/<dataset>/` 全套（用于快速迭代）

### 1.5 多任务评测器
- [ ] 实现 `tools/run_all.py`：
  - 扫描 `data/sample/`，对每个任务实例化 `MyHarness` 跑评测
  - **任务级并行**：`ProcessPoolExecutor`（多任务同时跑），任务内沿用 `ThreadPoolExecutor`（LLM 调用并发）
  - 每任务输出：accuracy / per-class accuracy top-bottom / token 用量 / 错误样本 N 条
  - 聚合输出：加权均值 + Markdown/JSON 报告
- [ ] 跑一遍 baseline（当前 zero-shot solution）做对照线

## Phase 2：Harness 策略迭代（约 12-16h）

### 2.1 baseline 调优
- [ ] V1: TF-IDF 检索 + few-shot prompt + 标签集列表 + 后处理（fallback 到合法标签）
- [ ] 在 sample benchmark 上跑全任务，记录每数据集准确率
- [ ] 错误分析：找最差的 3 个数据集，看错例分布

### 2.2 prompt 设计迭代
- [ ] 系统消息 vs user 消息组织方式
- [ ] few-shot 排序（相似度升序 / 降序 / 随机）
- [ ] 标签列表是否必给（OOD 任务可能很多标签）
- [ ] 选择题任务的特殊 prompt 模板

### 2.3 鲁棒性
- [ ] Prompt Injection 防御：用 system 消息明确指令边界，把 user 文本包在分隔符里
- [ ] 输出后处理：对不在标签集里的输出做最近邻匹配
- [ ] 在 banking77_injection 子集上验证

### 2.4 高级策略（按收益排）
- [ ] 多次采样投票（n=3）—— 评估 token / 时间代价是否值得
- [ ] 标签 vocab 自适应：根据 K 检索到的 demo 动态收窄候选标签集
- [ ] 多阶段：第一遍粗分类 → 第二遍细化（可能超 budget）
- [ ] Self-consistency / chain-of-prompt（在 budget 内尽量短的多步）

## Phase 3：报告与提交（约 4h）

- [ ] 整理探索文档.md → 探索报告 PDF
- [ ] 最终 solution.py 自检：import 合规、无 I/O、无 hack
- [ ] 在原 run.py（4 轮默认）上跑 final 验证
- [ ] 提交 solution.py + 探索报告 PDF

## Buffer

- [ ] 调试 / 重跑 / 最终提交前 sanity check
