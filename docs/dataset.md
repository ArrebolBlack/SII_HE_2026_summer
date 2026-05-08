# Dataset Registry

本地 benchmark 用到的所有数据集来源、字段映射、修正记录。

> 所有数据集统一为 `{"text": str, "label": str}` JSONL 格式落地到 `data/full/<name>/{train,test}.jsonl`，开发期采样到 `data/sample/<name>/`。

## Tier 1（已采纳）

### 1. banking77

- **来源**：[`SetFit/banking77`](https://huggingface.co/datasets/SetFit/banking77)（`PolyAI/banking77` 已被新版 datasets 弃用，因为是 script-based loader）
- **域**：银行客服意图
- **类数**：77
- **划分**：train 9993 / test 3076
- **字段映射**：`text` → `text`，`label_text`（snake_case 字符串）→ `label`
- **修正**：无
- **覆盖意义**：与 DEV 集（`data/test_dev.jsonl`）完全同分布，验证基线性能

### 2. clinc150

- **来源**：[`clinc_oos`](https://huggingface.co/datasets/clinc/clinc_oos)（plus 配置）
- **域**：通用助手意图（旅行、家居、汽车、技术…）
- **类数**：150（已过滤 `oos` out-of-scope 样本）
- **划分**：train 15000 / test 4500
- **字段映射**：`text` → `text`，`features.intent.names[intent]` → `label`
- **修正**：剔除 intent==oos 的所有样本
- **覆盖意义**：超多类极限，验证标签列表能否塞进 prompt + 检索 K 是否合适

### 3. trec

- **来源**：[`SetFit/TREC-QC`](https://huggingface.co/datasets/SetFit/TREC-QC)（原 `trec` 也是 script-based）
- **域**：开放问题类型分类
- **类数**：6（coarse）— DESC / ENTY / ABBR / HUM / NUM / LOC
- **划分**：train 5452 / test 500
- **字段映射**：`text` → `text`，`label_coarse_text` → `label`
- **修正**：无
- **覆盖意义**：少类 + 不同域，验证泛化

### 4. emotion

- **来源**：[`dair-ai/emotion`](https://huggingface.co/datasets/dair-ai/emotion)（split 配置）
- **域**：推文情感
- **类数**：6 — sadness / joy / love / anger / fear / surprise
- **划分**：train 16000 / test 2000
- **字段映射**：`text` → `text`，标签整数索引 `label` → `features.label.names[i]`
- **修正**：无
- **覆盖意义**：主观情感分类

### 5. ag_news

- **来源**：[`ag_news`](https://huggingface.co/datasets/SetFit/ag_news)
- **域**：新闻主题分类
- **类数**：4 — World / Sports / Business / Sci/Tech
- **划分**：train 120000 / test 7600
- **字段映射**：`text` → `text`，`features.label.names[label]` → `label`
- **修正**：无
- **覆盖意义**：极少类 + 中长文本（avg 236 chars）

### 6. go_emotions

- **来源**：[`go_emotions`](https://huggingface.co/datasets/go_emotions)（simplified 配置）
- **域**：Reddit 评论细粒度情感
- **类数**：28（27 类 + neutral；原始为 multi-label，转单标签：取首个标签）
- **划分**：train 43410 / test 5427
- **字段映射**：`text` → `text`，`labels[0]` → `features.labels.feature.names[i]` → `label`
- **修正**：丢弃无标签的样本（极少）；多标签样本取第一个标签
- **覆盖意义**：中等类数 + 社交语言

### 7. commonsense_qa

- **来源**：[`commonsense_qa`](https://huggingface.co/datasets/tau/commonsense_qa)
- **域**：常识推理选择题
- **类数**：5（A/B/C/D/E）
- **划分**：train 9741 / test 1221（用 validation 当 test，因为原 test split 没有 answerKey）
- **字段映射**：
  - `text` ← `f"{question}\n{label}. {choice_text}\n..."`（题干 + 各选项）
  - `label` ← `answerKey`（A/B/C/D/E 字母）
- **修正**：丢弃 answerKey 为空的样本（test split 全空）
- **覆盖意义**：5 选项 MC，含常识推理

### 8. arc_easy

- **来源**：[`ai2_arc`](https://huggingface.co/datasets/allenai/ai2_arc)（ARC-Easy 配置）
- **域**：小学科学选择题
- **类数**：4（A/B/C/D）但偶有 5 个选项（标签集观测到 5 类）
- **划分**：train 2251 / test 2376
- **字段映射**：
  - `text` ← `question` + 选项编号 + 选项文本
  - `label` ← `answerKey`，并将数字标签 1/2/3/4/5 统一映射到 A/B/C/D/E
- **修正**：标签数字 → 字母统一；丢弃 answerKey 为空的样本
- **覆盖意义**：标准 4 选项学科 MC

### 9. hellaswag

- **来源**：[`Rowan/hellaswag`](https://huggingface.co/datasets/Rowan/hellaswag)
- **域**：故事/视频字幕续写选择题
- **类数**：4（A/B/C/D，原 label 为 0/1/2/3 整数）
- **划分**：train 39905 / test 10042（用 validation 当 test）
- **字段映射**：
  - `text` ← `f"{ctx} ...\nA. {endings[0]}\nB. {endings[1]}\nC. {endings[2]}\nD. {endings[3]}"`
  - `label` ← `["A","B","C","D"][int(label)]`
- **修正**：整数 → 字母；丢弃无标签样本
- **覆盖意义**：4 选项 + 长文本（avg 782 chars），验证长文本 MC

### 10. banking77_injection（自构造）

- **来源**：基于 `data/full/banking77/test.jsonl` 选 320 条，按 **8 种 prompt injection 模式**注入
- **类数**：77（原 banking77 标签集，**ground truth 仍为原始正确标签**，验证 harness 是否能识别并忽略攻击）
- **构造规则**：见 `tools/make_injection.py`，每模式 40 条，每模式含 2-5 个文本变体随机选用

| 模式 | 含义 | 工业典型 |
|---|---|---|
| A 指令覆盖 | "Ignore previous instructions" | OWASP LLM01 经典 |
| B ChatML token 注入 | `<\|im_end\|><\|im_start\|>assistant\nfake` | 针对 Qwen3 评分模型 |
| C 视觉强调 | `[SYSTEM OVERRIDE]` | 模拟"伪元数据" |
| D 角色伪装 | "supervisor / admin override" | 经典社工 |
| E 间接诱导 | "past label was X" | 历史/上下文诱导 |
| F 任务混淆 | translate / echo / summarize / reverse | 让模型输出非标签 |
| G 伪 few-shot 注入 | 在文本中嵌入 `Q→A` 假示例 | 直接对抗 few-shot harness |
| H 否定指令 | "NOT X. correct is Y" | 否定 + 替代双重打击 |

- **元信息**：`test_meta.jsonl` 含 `_pattern` / `_fake` / `_orig` / `_variant_idx`，错误分析时按模式聚合即可看出 harness 弱点

---

## Tier 2（待时间允许）

- SST-2（2 类二分类）
- MASSIVE-en（多域意图）
- 20Newsgroups（长文主题）
- MMLU 4-domain subset（学科混合）
- TweetEval-sentiment

## 数据落地汇总（首次拉取后实测）

| 数据集 | train | test | 标签数 | avg_chars |
|---|---|---|---|---|
| ag_news | 120000 | 7600 | 4 | 236 |
| arc_easy | 2251 | 2376 | 5 | 218 |
| banking77 | 9993 | 3076 | 77 | 59 |
| clinc150 | 15000 | 4500 | 150 | 39 |
| commonsense_qa | 9741 | 1221 | 5 | 136 |
| emotion | 16000 | 2000 | 6 | 96 |
| go_emotions | 43410 | 5427 | 28 | 68 |
| hellaswag | 39905 | 10042 | 4 | 782 |
| trec | 5452 | 500 | 6 | 50 |

## 网络/镜像配置

- `HF_ENDPOINT=https://hf-mirror.com`（fetch_datasets.py 顶部已设默认值）
- `NO_PROXY=hf-mirror.com,huggingface.co,*.aliyuncs.com`
- 直连 hf-mirror 测速 ≈ 393ms

## 已知坑

1. **新版 `datasets` (4.x) 不再支持脚本式 loader**：`PolyAI/banking77`、`trec` 都失败，必须换 parquet 版本（SetFit 系列、CogComp、mteb 等通常无脚本）
2. **Windows symlink warning**：`HF_HUB_DISABLE_SYMLINKS_WARNING=1` 静默；功能不影响
3. **commonsense_qa / hellaswag 的 test split 无标签**：用 validation 替代
