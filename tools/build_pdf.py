"""把 docs/探索报告.md 转成 PDF。"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MD = ROOT / "docs" / "探索报告.md"
PDF = ROOT / "docs" / "探索报告.pdf"
# 若主 PDF 被占用（如用户正在查看），fallback 到副本路径
PDF_ALT = ROOT / "docs" / "探索报告_new.pdf"

try:
    from markdown_pdf import MarkdownPdf, Section
except ImportError:
    print("markdown_pdf not installed. pip install markdown-pdf")
    sys.exit(1)

text = MD.read_text(encoding="utf-8")
pdf = MarkdownPdf(toc_level=2, optimize=True)

# CSS：专业排版（中文字体优先 + 段落间距 + 表格自适应 + 代码块紧凑）
css = """
@page { size: A4; margin: 18mm 16mm; }
body {
    font-family: 'Microsoft YaHei', 'Source Han Sans CN', 'PingFang SC', 'Arial', sans-serif;
    font-size: 10.5pt;
    line-height: 1.65;
    color: #222;
}
h1 {
    font-size: 22pt;
    border-bottom: 2.5px solid #1a1a1a;
    padding-bottom: 6px;
    margin-top: 0;
    margin-bottom: 14pt;
}
h2 {
    font-size: 15pt;
    border-bottom: 1px solid #999;
    padding-bottom: 3px;
    margin-top: 22pt;
    margin-bottom: 10pt;
    color: #1a1a1a;
}
h3 {
    font-size: 12.5pt;
    margin-top: 14pt;
    margin-bottom: 8pt;
    color: #2a2a2a;
}
h4 {
    font-size: 11pt;
    margin-top: 10pt;
    margin-bottom: 6pt;
    color: #444;
}
p { margin: 6pt 0; }
ul, ol { margin: 4pt 0; padding-left: 22pt; }
li { margin: 2pt 0; }
table {
    border-collapse: collapse;
    margin: 8pt 0;
    width: 100%;
    font-size: 9.5pt;
    page-break-inside: avoid;
}
table, th, td {
    border: 1px solid #aaa;
    padding: 4px 7px;
    vertical-align: top;
    word-break: break-word;
}
th {
    background: #ececec;
    font-weight: bold;
    text-align: left;
}
tr:nth-child(even) { background: #f9f9f9; }
code {
    background: #f0f0f0;
    padding: 1px 4px;
    border-radius: 3px;
    font-family: 'Consolas', 'Courier New', monospace;
    font-size: 9.5pt;
    color: #c7254e;
}
pre {
    background: #f6f6f6;
    padding: 9px 12px;
    border-radius: 4px;
    border-left: 3px solid #888;
    overflow-x: auto;
    font-family: 'Consolas', 'Courier New', monospace;
    font-size: 9pt;
    line-height: 1.45;
    page-break-inside: avoid;
}
pre code {
    background: transparent;
    padding: 0;
    color: #222;
}
blockquote {
    color: #555;
    border-left: 4px solid #aaa;
    margin: 8pt 0 8pt 0;
    padding: 4pt 12pt;
    background: #fafafa;
    font-style: normal;
}
hr {
    border: none;
    border-top: 1px solid #ccc;
    margin: 14pt 0;
}
strong { color: #111; }
"""

pdf.add_section(Section(text, toc=True), user_css=css)
pdf.meta["title"] = "Harness Engineering 考核探索报告"
pdf.meta["author"] = "Harness Engineering 考生"
out = PDF
try:
    pdf.save(str(out))
except Exception as e:
    if "Permission denied" in str(e) or "denied" in str(e).lower():
        out = PDF_ALT
        pdf.save(str(out))
        print(f"[note] 主 PDF 被占用，输出到副本路径")
    else:
        raise
print(f"OK -> {out.relative_to(ROOT)} ({out.stat().st_size / 1024:.1f} KB)")
