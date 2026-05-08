"""V13 截断行为快速验证"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import solution
from llm_client import call_llm, count_tokens, count_messages_tokens

h = solution.MyHarness(call_llm, count_tokens, count_messages_tokens, 2048)

# 档 1：短 query 应原样
short = "I lost my card yesterday"
out1 = h._smart_truncate(short, 800)
print(f"[short]  in={count_tokens(short)}tk  out={count_tokens(out1)}tk  unchanged={out1 == short}")

# 档 2：中等长 query（约 1000 tk）
medium = ("The quick brown fox jumps over the lazy dog. " * 80) + "CONCLUSION: my card is stolen."
mt = count_tokens(medium)
out2 = h._smart_truncate(medium, 800)
print(f"[medium] in={mt}tk  out={count_tokens(out2)}tk  has_marker={chr(10) + '...' + chr(10) in out2}")
print(f"  prefix : {out2[:60]!r}")
print(f"  suffix : {out2[-60:]!r}")

# 静态压缩档 3 长度（不实际调 LLM）
long_text = ("The quick brown fox jumps over the lazy dog. " * 200) + "OPTIONS: A. red B. blue C. green D. yellow"
lt = count_tokens(long_text)
out3 = h._static_head_tail_truncate(long_text, 800)
print(f"[long-static] in={lt}tk  out={count_tokens(out3)}tk  preserves_options={'OPTIONS' in out3}")
print(f"  suffix: {out3[-60:]!r}")
