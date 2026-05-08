# SII_HE_2026_summer

面向小语言模型（Qwen3-8B、prompt 预算 2048 token）的 few-shot 文本分类与选择题 Harness。本仓库是 **「Harness Engineering 2026 夏」考核** 的提交版本及完整迭代记录。

> **★ 本项目全程由 AI Agent（Claude Code, Opus 4.7 with 1M context）自主迭代开发。**
> 包括方向选择、数据诊断、方案实施、A/B 验证、失败回滚、文档撰写在内，所有工作均由 agent 自主完成；人类仅负责定义目标、提供 API key、做最终审核。整个迭代过程的日志可在 `docs/progress.md` 与各版本 `docs/v*_*.md` 中追溯。

最终交付的 `solution.py` 共 888 行，从 zero-shot baseline（12.7%）演进到 V14+V17+V22+V25 架构，在本地 15 任务基准上 4-run macro 准确率约 71.7%。

---

## 核心成果

- **本地 15 任务基准上 macro 准确率 ≈ 71.7%**（4-run 平均），由 12.7% zero-shot 起点累积 +59pt。
- **两个针对小模型的大胆创新通过 4-run 验证**：
  - **V22 Compositional Attribute Reasoning** —— 让 LLM 为每标签生成结构化属性元组 `[attr=value]`，注入 prompt 替代自然语言描述；研究文献中唯一通过验证的方向。
  - **V25 Label-Centroid Prior** —— TF-IDF 标签 centroid 作为独立检索先验，与 V17 不确定性多阶段中的 LLM Top3 取并集；在 newsgroups20 任务上 +3.33pt（4-run 验证）。理论根基为 ICML 2021 *Calibrate Before Use* + 经典 Rocchio 标签原型。
- **20 个失败方向被诚实记录**（V4-F 投票、V6 字符 ngram、V9 重试、V10 NOT 邻居、V11 MMR、V15 BM25、V16/V20/V21/V23/V24 多阶段变体、V25b/V26/V27/V28/V29/V30/V31 扩展）。大胆方向 + 调研推荐 87% 失败率（20/23）。
- **核心方法论收获**：*干预的有效性取决于 baseline 信号本身的质量。仅在弱 baseline 上加强信号；不在强 baseline 上多此一举。* 这条原则统一解释了 5 个失败的扩展方向。

---

## 仓库结构

```
solution.py            # 唯一被评分系统看到的文件（V14+V17+V22+V25, 888 行）
harness_base.py        # Harness 基类（题目方提供，禁止修改）
run.py                 # 本地评测脚本（默认 4-run）
llm_client.py          # LLM 客户端（OpenAI 兼容，支持环境变量配置）
requirements.txt       # openai, transformers, numpy
tokenizer/             # 本地 Qwen3-8B tokenizer（用于 token 计数与截断）
data/
  train_dev.jsonl      # 题目方提供的训练流
  test_dev.jsonl       # 题目方提供的开发集（539 条）
  sample/              # 自建 15 任务本地 benchmark
docs/
  探索报告.md / .pdf   # 完整探索报告（中文，9 个章节）
  v*_*.md              # 31 个版本的逐轮运行日志
  progress.md          # 按日记录的迭代日志
tools/                 # 开发与分析脚本（不属于提交内容）
```

---

## 快速开始

```bash
pip install -r requirements.txt          # openai, transformers, numpy

# 配置 LLM endpoint（以下三种方式选其一）：
export LLM_BASE_URL="https://your-endpoint/v1"
export LLM_API_KEY="sk-xxx"
export LLM_MODEL="qwen3-8b"
# 或者直接编辑 llm_client.py 顶部的 BASE_URL / API_KEY / MODEL。

python llm_client.py                     # API 连通性 smoke test
python run.py                            # 4-run 本地评测
python run.py --runs 1 --workers 50      # 单轮快速验证
```

评分系统使用 `Qwen3-8B`（非思考模式），本地 `tokenizer/` 与之一致。

---

## 最终架构

```
update(text, label):                                    # 文本与标签的清洗
    text   = strip_ctrl_chars(text); strip_chat_template_tokens(text)
    label  = strip_ctrl_chars(label).strip()
    memory.append((text, label))

predict(text):                                          # lazy 索引 + 双重检查锁
    text = sanitize(text); smart_truncate_3_tier(text, 800)

    if not is_mc and len(labels) > 30:                  # 大类数走分治粗筛
        return _predict_hierarchical(text)              #   标签按相关度排序 → 切段 → 每段 Top-5 → reduce → Stage 2
    if not is_mc and len(labels) >= 8:                  # 中类数走不确定性多阶段
        return _predict_single_uncertain(text)          #   Stage A: [Confidence, Top3, Label]
                                                         #   非 HIGH 时: 取 LLM Top3 与 centroid Top-K 并集 → Stage B
    return single_stage_cot_lite(text)                  # 小类数 / 选择题: 单阶段 Reason+Label
```

Harness 工程 7 层中本工作覆盖了 6 层（除外部 Tool 调用）：

| 层 | 实现 |
|---|---|
| 系统提示词的分层组装 | `_SYS_CLASSIFY` / `_SYS_MC` / `_SYS_CLASSIFY_UNCERTAIN` / Stage 2 / segment system；任务形式自适应 |
| 上下文工程 | TF-IDF 检索 + 预算贪心装填 + 升序排列 + safety net + 三档智能截断 + V25 标签 centroid 先验 |
| 工具集 | 不适用（单步分类，借助 LLM 自身能力） |
| 子 Agent 编排 | 分治粗筛：每段 LLM 是「筛选 sub-agent」、Stage 2 是「仲裁 agent」、Reduce 是「聚合 agent」 |
| 生命周期 Hooks | `_sanitize_text` / `_normalize_label` / `_build_index` / 三层后处理 fallback / 倒排索引 |
| 权限沙箱（防注入） | 四道墙：`<<<>>>` 包裹 + system 攻击黑名单 + 分治分段稀释诱饵 + V8 wrapper 警示 + V12 模板 token 剥离 |
| 主循环 | 分治多阶段调用 + 后处理 fallback；V9 重试以开关形式保留但默认禁用 |

---

## 迭代时间线（v1 benchmark 上的 Macro）

| 版本 | 主题 | Macro | Δ |
|---|---|---|---|
| V0 | zero-shot baseline | 12.73 | 起点 |
| V1 | TF-IDF 检索 + few-shot + 标签集 + 后处理 | 69.18 | **+56.4** |
| V2 | 分层 system + 8 类攻击黑名单 | 69.10 | injection +14 |
| V3 | 选择题用简化 system（修 V2 副作用） | 70.30 | 选择题恢复 |
| V4 | CoT lite (Reason + Label) | 73.60 | +3.3 |
| V5 | 大类数下自适应分治粗筛 | 75.51 | banking77 +4 / injection +13 |
| V7 | 生命周期 Hooks（清洗 + 倒排索引） | 75.77 | 工程性收益 |
| V8 | input wrapper（阈值 ≥2 启用） | 75.99 | 第二道防御墙 |
| V12 | 输入端模板 token 剥离 | 76.03 | injection +3.5 |
| V13 | 三档智能截断 | 75.81 | 鲁棒性保险 |
| V14 | 标签语义检测 + medical 数据语义化 | medical +31.6 | OOD ID 标签修复 |
| V17 | 不确定性多阶段（V16 修正） | go_emotions / news +2-3 | 弱 baseline 精分 |
| V22 | Compositional Attribute Reasoning | 跨任务平均 +0.75 | 唯一通过的研究方向 |
| **V25** | **Label-Centroid Prior** | **newsgroups20 +3.33（4-run）** | **核心创新** |

完整失败方向汇总（含每条根因分析）见 `docs/探索报告.md` 第 5 章。

---

## 关键方法论收获

1. **数据驱动优于直觉驱动**。V3 的错误诊断给出 67%（推理错）/ 33%（检索错）的比例，直接挽救了 V4 的方向选择。
2. **LLM 的错误是确定性的，不是噪声**。V4-F 多次采样投票（n=3）在所有任务上提升均为 0；T=1.0 下 LLM 对同一输入会连续输出同一个错误。
3. **大类数任务上让 LLM 在小标签集合里筛选**。V5 在 banking77（77 类）上即使一次「塞得下」全部标签，分治后仍提升 +4。
4. **prompt 工程的平台期来得比预期早**。V5 之后所有「复杂改动」（wrapper / 重试 / 投票）只能挤出 ≤ 0.5pt；要再突破必须改输入条件本身（V12 模板 token 剥离 +3.5 是最朴素的一招）。
5. **强模型上的工程经验不能直接迁移到小模型**。研究文献推荐方案在 Qwen3-8B 上失败率 5/8（62.5%）；简单清晰的输入纯化（V7+V12）反而比复杂的信号工程更稳。
6. **干预的有效性取决于 baseline 信号质量** ★。V25 在 V17 这一弱 baseline 路径上成功；但 V25b、V27、V28、V29、V30 把同样的 centroid 思路扩展到强 baseline 路径（单阶段已看到完整标签集 + 充足 demo；分治已多轮 LLM 段筛 + reduce）—— 全部失败。**仅在弱 baseline 上加强信号；不在强 baseline 上多此一举**。

---

## 题目方约束（由 `tools/self_check.py` 强制执行）

- 仅允许修改 `MyHarness` 类的内部
- imports 仅允许 Python 标准库 + `numpy` + `harness_base`；**禁止** `openai` / `sklearn` / `torch` 等
- 禁止任何文件 I/O
- `predict(text)` 不允许通过任何途径获取 label
- 单次 prompt token 数若超过 `max_prompt_tokens`，将被评分系统自动从 messages 尾部截断

`tools/self_check.py` 在 AST 层面扫描 imports 与禁用调用，并跑 4-worker × 10-predict 的线程安全 smoke test。提交前必须 5/5 PASS。

---

## 复现本地基准

```bash
python tools/run_all.py --runs 4 --workers 20 --report docs/v25_full_4runs.md
```

15 个任务：`ag_news`, `arc_easy`, `banking77`, `banking77_injection`, `banking77_long`, `banking77_mixed`, `clinc150`, `commonsense_qa`, `emotion`, `go_emotions`, `hellaswag`, `ledgar`, `medical_abstracts`, `newsgroups20`, `trec`。

每个任务约 200 条开发样本，4 runs 在常见免费额度下约 30-45 分钟完成（含限流退避）。每任务的准确率与 confusion top-5 会写入指定的报告文件。

---

## 关于「Agent 自主迭代开发」

本仓库的全部内容（含 `solution.py`、`docs/` 下所有探索报告与运行日志、`tools/` 下的实验脚本与分析工具）由 Claude Code（Opus 4.7, 1M context）自主完成。具体形态包括：

- **方向决策**：由 agent 基于错误诊断数据自主选择下一版攻克方向（如 V3 → V4 由 67/33 错误分布决定攻推理而非检索）。
- **方案实施**：agent 直接编辑 `solution.py`，每次只动一处变量。
- **数据驱动 A/B**：agent 编写 `tools/compare_v*.py` 跑对比实验，决定保留或回滚。
- **失败诚实记录**：agent 把每次失败方向写为 `_xxx_enabled = False` 开关 + 失败根因注释，保留至探索报告中。
- **文档撰写**：探索报告 9 个章节、`docs/v*_*.md` 31 个版本日志、`docs/progress.md` 时间线均由 agent 自主撰写。

人类的角色限于：(1) 定义任务目标与提交要求，(2) 提供 LLM API 凭证，(3) 偶尔回答业务问题（如「我希望你做更大胆的探索」），(4) 在最终提交前做合规审核。

完整迭代轨迹可在 `docs/progress.md` 中按日追溯。

---

## License

本仓库基于 **Apache License 2.0** 开源，详见 `LICENSE` 文件。

题目原始 PDF（`Harness Engineering 考核说明（2026年夏）.pdf`）与题目方提供的 `data/train_dev.jsonl` / `data/test_dev.jsonl` 的版权归原作者所有，本仓库仅做复现用途；如需再分发请先与题目方确认。

`tokenizer/` 下的 Qwen3-8B tokenizer 文件由 Alibaba Cloud / Qwen 团队按各自许可证发布，请查阅 `tokenizer/*` 内的说明。

---

## 致谢

- V25 的理论根基：Zhao et al., *Calibrate Before Use: Improving Few-Shot Performance of Language Models* (ICML 2021)，以及经典 Rocchio 标签原型。
- 题目由 SII Harness Engineering 2026 夏季课程提供，感谢原始题目作者的设计。
- AI 编程工具：[Claude Code](https://claude.com/claude-code) (Anthropic)，模型 `claude-opus-4-7` (1M context)。
