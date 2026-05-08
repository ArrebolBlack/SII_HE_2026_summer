# SII_HE_2026_summer

A small-language-model harness for few-shot text classification and multiple-choice QA, built for the **Harness Engineering 2026 Summer** take-home exam (Qwen3-8B, 2048-token prompt budget).

The graded artifact is a single file `solution.py`. This repo additionally documents the full iteration log: 31 versions across data-driven small-step iteration, with around 20 honestly-recorded failed exploration directions.

---

## Highlights

- **Final macro accuracy ≈ 71.7%** across 15 local benchmark tasks (4-run mean), starting from a 12.7% zero-shot baseline.
- **Two large-model-style innovations validated on a small model**:
  - **V22 Compositional Attribute Reasoning** — structured `[attr=value]` per-label tuples beat natural-language label descriptions.
  - **V25 Label-Centroid Prior** — TF-IDF label centroid as an independent retrieval prior, fused with LLM Top-3 in the V17 uncertain Stage B; +3.33pt on `newsgroups20` (4-run validated).
- **Honest failure log of ~20 directions** (V4-F voting, V6 char n-gram, V9 retry, V10 NOT-neighbor, V11 MMR, V15 BM25, V16/V20/V21/V23/V24 multi-stage variants, V25b/V26/V27/V28/V29/V30/V31 extensions). 87% failure rate (20/23) on bold or research-recommended directions.
- **Methodological takeaway**: *the effectiveness of an intervention depends on baseline signal quality. Augment weak baselines; don't decorate strong ones.* This single observation explains five of the failed extensions.

---

## Repository layout

```
solution.py            # the only file the grader sees (V14+V17+V22+V25, 888 lines)
harness_base.py        # Harness base class (do not modify; provided by grader)
run.py                 # local evaluation driver (4-run by default)
llm_client.py          # LLM client (OpenAI-compatible, configurable via env vars)
requirements.txt       # openai, transformers, numpy
tokenizer/             # local Qwen3-8B tokenizer (token counting, truncation)
data/
  train_dev.jsonl      # provided training stream
  test_dev.jsonl       # provided dev set (539 items)
  sample/              # 15-task local benchmark (used during development)
docs/
  探索报告.md / .pdf   # full exploration report (Chinese, ~9 chapters)
  v*_*.md              # per-version run logs
  progress.md          # day-by-day progress journal
tools/                 # development & analysis scripts (not part of submission)
```

---

## Quick start

```bash
pip install -r requirements.txt          # openai, transformers, numpy

# Configure the LLM endpoint (any of the three works):
export LLM_BASE_URL="https://your-endpoint/v1"
export LLM_API_KEY="sk-xxx"
export LLM_MODEL="qwen3-8b"
# OR edit BASE_URL / API_KEY / MODEL at the top of llm_client.py.

python llm_client.py                     # smoke test connectivity
python run.py                            # 4-run local evaluation
python run.py --runs 1 --workers 50      # quick single-run sanity
```

The grader uses `Qwen3-8B` (non-thinking mode) with the local tokenizer in `tokenizer/`.

---

## Architecture (final version)

```
update(text, label):                                    # text & label sanitization
    text   = strip_ctrl_chars(text); strip_chat_template_tokens(text)
    label  = strip_ctrl_chars(label).strip()
    memory.append((text, label))

predict(text):                                          # lazy index, double-checked locking
    text = sanitize(text); smart_truncate_3_tier(text, 800)

    if not is_mc and len(labels) > 30:                  # large-class divide-and-conquer
        return _predict_hierarchical(text)              #   sort labels → segment → top-5 per segment → reduce → stage 2
    if not is_mc and len(labels) >= 8:                  # mid-class uncertainty multi-stage
        return _predict_single_uncertain(text)          #   stage A: [Confidence, Top3, Label]
                                                         #   if not HIGH: union(Top3, centroid Top-K) → stage B
    return single_stage_cot_lite(text)                  # small-class / MC: one-shot Reason+Label
```

Seven Harness layers covered (out of 7; the only excluded one is external Tool-use):

| Layer | Implementation |
|---|---|
| Layered system prompts | `_SYS_CLASSIFY`, `_SYS_MC`, `_SYS_CLASSIFY_UNCERTAIN`, segment system; task-form adaptive |
| Context engineering | TF-IDF retrieval + greedy budget packing + ascending order + safety net + 3-tier smart truncation + V25 label-centroid prior |
| Tools | N/A (single-step classification) |
| Sub-agent orchestration | Hierarchical: per-segment LLM as filter sub-agent + Stage 2 as arbiter + Reduce as aggregator |
| Lifecycle hooks | `_sanitize_text`, `_normalize_label`, `_build_index`, three-layer postprocess fallback, inverted index |
| Permission / sandbox | Four-wall injection defense: `<<<>>>` wrapping + system-prompt blacklist + segment dilution + V8 wrapper alert + V12 template-token stripping |
| Main loop | Hierarchical multi-stage + postprocess fallback (V9 retry kept as a switch, default off) |

---

## Iteration timeline (Macro on the v1 benchmark)

| Version | Theme | Macro | Δ |
|---|---|---|---|
| V0 | zero-shot baseline | 12.73 | start |
| V1 | TF-IDF retrieval + few-shot + label set + postprocess | 69.18 | +56.4 |
| V2 | layered system + 8-class attack blacklist | 69.10 | injection +14 |
| V3 | simplified system for MC tasks | 70.30 | MC recovers |
| V4 | CoT lite (Reason + Label) | 73.60 | +3.3 |
| V5 | divide-and-conquer for large class counts | 75.51 | banking77 +4 / injection +13 |
| V7 | lifecycle hooks (sanitization + inverted index) | 75.77 | engineering bonus |
| V8 | input wrapper (threshold ≥2) | 75.99 | second defense wall |
| V12 | template-token stripping | 76.03 | injection +3.5 |
| V13 | 3-tier smart truncation | 75.81 | robustness insurance |
| V14 | label-semantic detection + medical mapping | medical +31.6 | OOD ID-label fix |
| V17 | uncertainty multi-stage (V16 fixed) | go_emotions / news +2-3 | weak-baseline refine |
| V22 | Compositional Attribute Reasoning | mean +0.75 | only validated research direction |
| V25 | Label-Centroid Prior | newsgroups20 +3.33 (4-run) | core finding |

The full failure log lives in `docs/探索报告.md` §5 with root-cause analysis for each retired direction.

---

## Key methodological takeaways

1. **Data-driven beats intuition.** A 67/33 error decomposition (LLM-already-saw-correct-demo vs retrieval-failure) at V3 saved V4 from a wrong direction.
2. **LLM errors are deterministic, not noise.** V4-F majority voting at *T*=1.0 yielded zero gain — same prompt converges to the same wrong answer.
3. **For large class counts, let the LLM choose within small subsets.** V5 partitioning gave +4 on banking77 even when the full 77-class list fits in budget.
4. **Prompt-engineering hits a plateau early.** After V5, complex add-ons gave ≤0.5pt; only changes to the input itself (V12 template stripping) broke through.
5. **Strong-model recipes don't transfer to small models.** ~62% of GPT-4-grade research recommendations regressed on Qwen3-8B.
6. **Intervention effectiveness depends on baseline signal quality.** V25 succeeds on the V17 weak-baseline path; V25b/V27/V28/V29/V30 (same idea on strong-baseline paths) all fail. *Augment weak baselines, don't decorate strong ones.*

---

## Constraints (enforced by the grader, replicated by `tools/self_check.py`)

- Only `MyHarness` body is editable.
- Imports limited to Python stdlib + `numpy` + `harness_base`. No `openai`, `sklearn`, `torch`, etc.
- No file I/O of any kind.
- `predict(text)` must not look up labels out-of-band.
- Prompts beyond `max_prompt_tokens` are silently truncated from the message tail by the grader.

`tools/self_check.py` runs an AST-level scan + a 4-worker × 10-predict thread-safety smoke test. It must remain 5/5 PASS before any submission.

---

## Reproducing the local benchmark

```bash
python tools/run_all.py --runs 4 --workers 20 --report docs/v25_full_4runs.md
```

Tasks (15 in total): `ag_news`, `arc_easy`, `banking77`, `banking77_injection`, `banking77_long`, `banking77_mixed`, `clinc150`, `commonsense_qa`, `emotion`, `go_emotions`, `hellaswag`, `ledgar`, `medical_abstracts`, `newsgroups20`, `trec`.

Per-task accuracy and confusion top-5 are written to the report file. Each task ≈ 200 dev items, 4 runs ≈ 30-45 min wall clock under typical free-tier rate limits.

---

## License

Released under the Apache License 2.0 — see `LICENSE`.

The original take-home spec PDF (`Harness Engineering 考核说明（2026年夏）.pdf`) and the provided dev-set JSONL files (`data/train_dev.jsonl`, `data/test_dev.jsonl`) belong to their original authors and are kept here only for replication; please confirm with the spec authors before redistributing.

The Qwen3-8B tokenizer files under `tokenizer/` are released by Alibaba Cloud / Qwen team under their own license; check `tokenizer/*` for details.

---

## Acknowledgments

- Theoretical inspiration for V25: Zhao et al., *Calibrate Before Use: Improving Few-Shot Performance of Language Models* (ICML 2021), and the classic Rocchio label prototype.
- The take-home exam was provided by the SII Harness Engineering 2026 summer course; the contribution of the original spec authors is gratefully acknowledged.
