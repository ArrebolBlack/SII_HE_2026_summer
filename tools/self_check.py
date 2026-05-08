"""
solution.py 提交前自检：
  1. 只 import 允许的库（stdlib + numpy + harness_base）
  2. 不调用文件 I/O / 网络 I/O / 子进程
  3. 接口签名正确（MyHarness 继承 Harness，update/predict 存在）
  4. 线程安全 smoke test：双线程并发 predict 不出错
"""
import ast
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOLUTION = ROOT / "solution.py"
sys.path.insert(0, str(ROOT))

# 允许的顶级模块
ALLOWED_TOP_LEVEL = {
    "math", "re", "json", "random", "collections", "threading",
    "itertools", "functools", "string", "typing", "os.path",  # os.path 仅用于路径
    "numpy",
    "harness_base",
}
# 黑名单：禁止的函数（调用即标记）
FORBIDDEN_CALLS = {
    "open",          # 文件 I/O
    "input",         # 用户输入
    "compile",       # 动态编译
    "exec", "eval",  # 动态执行
    "__import__",    # 动态导入
}
# 黑名单：禁止的模块属性（如 os.system）
FORBIDDEN_ATTR = {
    ("os", "system"),
    ("os", "popen"),
    ("os", "remove"),
    ("os", "rename"),
    ("os", "mkdir"),
    ("os", "rmdir"),
    ("os", "unlink"),
    ("os", "environ"),
    ("subprocess", "run"),
    ("subprocess", "Popen"),
    ("subprocess", "call"),
    ("urllib", "request"),
    ("requests", "get"),
    ("requests", "post"),
    ("socket", "socket"),
    ("pathlib", "Path"),     # 间接路径访问
}


def check_imports(tree):
    """返回违规 import 列表"""
    bad = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                top = alias.name.split(".")[0]
                if top not in ALLOWED_TOP_LEVEL:
                    bad.append(f"import {alias.name}")
        elif isinstance(node, ast.ImportFrom):
            mod = (node.module or "").split(".")[0]
            if mod and mod not in ALLOWED_TOP_LEVEL:
                bad.append(f"from {node.module} import ...")
    return bad


def check_calls(tree):
    """返回违规调用列表"""
    bad = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            f = node.func
            if isinstance(f, ast.Name) and f.id in FORBIDDEN_CALLS:
                bad.append(f"{f.id}(...) at line {node.lineno}")
            elif isinstance(f, ast.Attribute):
                if isinstance(f.value, ast.Name):
                    pair = (f.value.id, f.attr)
                    if pair in FORBIDDEN_ATTR:
                        bad.append(f"{f.value.id}.{f.attr}(...) at line {node.lineno}")
    return bad


def check_string_literals(src):
    """检查源码中是否有可疑字符串（如内联 base64 编码的测试集）"""
    suspicious = []
    lines = src.split("\n")
    for i, line in enumerate(lines, 1):
        if len(line) > 200 and line.count("=") < 5:  # 长行 + 少 = 可能是 base64
            if "==" in line or len(line.replace(" ", "").replace('"', '')) > 180:
                suspicious.append(f"line {i}: long string (len={len(line)})")
    return suspicious


def check_interface():
    """实例化测试"""
    from solution import MyHarness
    from harness_base import Harness
    if not issubclass(MyHarness, Harness):
        return ["MyHarness does not inherit from Harness"]
    # smoke
    def fake_call(_): return "Reason: x\nLabel: a"
    def fake_count(s): return len(s) // 4 if s else 0
    def fake_count_msgs(msgs): return sum(fake_count(m.get("content", "")) for m in msgs)
    h = MyHarness(fake_call, fake_count, fake_count_msgs, 2048)
    h.update("Hello world", "a")
    h.update("Goodbye", "b")
    pred = h.predict("Hi there")
    if not isinstance(pred, str):
        return [f"predict() returned non-str: {type(pred)}"]
    return []


def check_thread_safety():
    """双线程并发 predict 不崩"""
    from solution import MyHarness
    def fake_call(msgs):
        return "Reason: ok\nLabel: a"
    def fake_count(s): return len(s) // 4 if s else 0
    def fake_count_msgs(msgs): return sum(fake_count(m.get("content", "")) for m in msgs)
    h = MyHarness(fake_call, fake_count, fake_count_msgs, 2048)
    for i in range(50):
        h.update(f"sample text {i}", "a" if i % 2 == 0 else "b")
    errors = []
    def worker():
        try:
            for _ in range(10):
                h.predict("test query " * 5)
        except Exception as e:
            errors.append(f"thread err: {type(e).__name__}: {e}")
    threads = [threading.Thread(target=worker) for _ in range(4)]
    for t in threads: t.start()
    for t in threads: t.join()
    return errors


def main():
    src = SOLUTION.read_text(encoding="utf-8")
    tree = ast.parse(src)

    print("=" * 60)
    print(f"Checking {SOLUTION.name} ({len(src)} chars, {src.count(chr(10))+1} lines)")
    print("=" * 60)

    sections = []
    bad_imports = check_imports(tree)
    sections.append(("Imports (only stdlib + numpy + harness_base)", bad_imports))
    bad_calls = check_calls(tree)
    sections.append(("Forbidden calls (I/O, exec, env, ...)", bad_calls))
    sus_strings = check_string_literals(src)
    sections.append(("Suspicious long string literals (encoded test data?)", sus_strings))
    iface = check_interface()
    sections.append(("Interface (MyHarness inherits Harness, update/predict OK)", iface))
    thread_err = check_thread_safety()
    sections.append(("Thread safety (4 workers x 10 predicts)", thread_err))

    all_pass = True
    for name, issues in sections:
        if not issues:
            print(f"  [PASS] {name}")
        else:
            all_pass = False
            print(f"  [FAIL] {name}")
            for x in issues:
                print(f"         - {x}")

    print("=" * 60)
    print(f"OVERALL: {'PASS' if all_pass else 'FAIL'}")


if __name__ == "__main__":
    main()
