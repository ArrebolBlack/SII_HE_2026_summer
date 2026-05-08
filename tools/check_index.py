"""检查 V6 字符 n-gram 索引规模（无需 LLM）"""
import sys, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from llm_client import count_tokens, count_messages_tokens
from solution import MyHarness


def fake_call(_): return ""

for task in ["banking77", "clinc150", "emotion", "ag_news"]:
    train = [json.loads(l) for l in open(ROOT / f"data/sample/{task}/train.jsonl", encoding="utf-8")]
    h = MyHarness(fake_call, count_tokens, count_messages_tokens, 2048)
    for it in train:
        h.update(it["text"], it["label"])
    h._build_index()
    word_v = len(h._vocab)
    char_v = len(h._char_vocab)
    n = len(h.memory)
    word_mem = (word_v * n * 4) / 1024  # KB
    char_mem = (char_v * n * 4) / 1024
    print(f"{task:>14} N={n:>4}  word_vocab={word_v:>5}  char_vocab={char_v:>5}  "
          f"mem(word)={word_mem:>6.0f}KB  mem(char)={char_mem:>6.0f}KB")
