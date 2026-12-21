#!/usr/bin/env python3
"""
Zero-dependency Chinese web novel DOCX exporter (pure Python 3 stdlib, no python-docx needed).
Outputs a clean, human-typeset OOXML .docx compatible with Fanqie/Qimao/WPS/Word/email submission:
  - Heading 1 ('第X章 副标题', Heiti 14pt bold) for automatic chapter splitting
  - Songti 12pt body, 2-char first-line indent, 1.5x line spacing
  - Strips accidental Markdown ** and converts stray ASCII straight quotes to Chinese curly quotes

Example:
  python3 export_clean_docx.py \
    --chapters-dir "/path/to/精修稿" \
    --range 1..10 \
    --out "/path/to/book_ch1_10.docx"
"""

import argparse
import re
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

CONTENT_TYPES_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>"""

RELS_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""

WORD_RELS_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>"""

STYLES_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal">
    <w:name w:val="Normal"/>
    <w:rPr>
      <w:rFonts w:ascii="宋体" w:eastAsia="宋体" w:hAnsi="宋体"/>
      <w:sz w:val="24"/>
      <w:szCs w:val="24"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading1">
    <w:name w:val="heading 1"/>
    <w:basedOn w:val="Normal"/>
    <w:pPr>
      <w:keepNext/>
      <w:spacing w:before="240" w:after="120"/>
      <w:outlineLvl w:val="0"/>
    </w:pPr>
    <w:rPr>
      <w:rFonts w:ascii="黑体" w:eastAsia="黑体" w:hAnsi="黑体"/>
      <w:b/>
      <w:sz w:val="28"/>
      <w:szCs w:val="28"/>
    </w:rPr>
  </w:style>
</w:styles>"""


def parse_range(spec: str):
    if ".." in spec:
        a, b = spec.split("..", 1)
        return list(range(int(a), int(b) + 1))
    return [int(x.strip()) for x in spec.split(",") if x.strip()]


def find_chapter_file(chapters_dir: Path, num: int) -> Path:
    for name in (f"第{num:03d}章.md", f"第{num:02d}章.md", f"第{num}章.md", f"ch{num:03d}.md", f"ch{num}.md"):
        p = chapters_dir / name
        if p.exists():
            return p
    raise FileNotFoundError(f"Chapter {num} not found in {chapters_dir}")


def normalize_zh_quotes(text: str) -> str:
    out, open_q = [], True
    for ch in text:
        if ch == '"':
            out.append("“" if open_q else "”")
            open_q = not open_q
        else:
            out.append(ch)
    return "".join(out)


def clean_line(ln: str) -> str:
    ln = ln.strip()
    ln = re.sub(r"\*\*(.+?)\*\*", r"\1", ln)
    return normalize_zh_quotes(ln)


def p_heading(text: str) -> str:
    t = escape(text)
    return (
        '<w:p>'
        '<w:pPr><w:pStyle w:val="Heading1"/></w:pPr>'
        f'<w:r><w:t xml:space="preserve">{t}</w:t></w:r>'
        '</w:p>'
    )


def p_body(text: str) -> str:
    t = escape(text)
    return (
        '<w:p>'
        '<w:pPr>'
        '<w:spacing w:after="80" w:line="360" w:lineRule="auto"/>'
        '<w:ind w:firstLineChars="200" w:firstLine="480"/>'
        '</w:pPr>'
        f'<w:r><w:t xml:space="preserve">{t}</w:t></w:r>'
        '</w:p>'
    )


def main():
    ap = argparse.ArgumentParser(description="Zero-dependency clean Chinese web novel DOCX exporter")
    ap.add_argument("--chapters-dir", required=True)
    ap.add_argument("--range", required=True, help="e.g. 1..10 or 74..81")
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="", help="Optional book title header (omit for Fanqie auto-split upload)")
    args = ap.parse_args()

    chapters_dir = Path(args.chapters_dir).resolve()
    nums = parse_range(args.range)

    xml_parts = []
    if args.title:
        t = escape(clean_line(args.title))
        xml_parts.append(
            '<w:p><w:pPr><w:spacing w:after="200"/></w:pPr>'
            '<w:r><w:rPr><w:rFonts w:ascii="黑体" w:eastAsia="黑体" w:hAnsi="黑体"/>'
            '<w:b/><w:sz w:val="32"/></w:rPr>'
            f'<w:t xml:space="preserve">{t}</w:t></w:r></w:p>'
        )

    total_chars = 0
    for num in nums:
        p = find_chapter_file(chapters_dir, num)
        lines = p.read_text(encoding="utf-8").strip().splitlines()
        m = re.match(r"^#\s*(第\d+章\s+.+)$", lines[0].strip())
        if not m:
            sys.exit(f"ERROR: Invalid chapter header in {p}: {lines[0]}")
        xml_parts.append(p_heading(clean_line(m.group(1))))
        for raw in lines[1:]:
            ln = clean_line(raw)
            if not ln:
                continue
            total_chars += len(re.sub(r"\s+", "", ln))
            xml_parts.append(p_body(ln))

    document_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        '<w:body>'
        + "".join(xml_parts)
        + '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
        '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440"/></w:sectPr>'
        '</w:body></w:document>'
    )

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", CONTENT_TYPES_XML)
        zf.writestr("_rels/.rels", RELS_XML)
        zf.writestr("word/_rels/document.xml.rels", WORD_RELS_XML)
        zf.writestr("word/styles.xml", STYLES_XML)
        zf.writestr("word/document.xml", document_xml)

    print(f"OK: Exported {len(nums)} chapters ({total_chars:,} chars) -> {out_path}")


if __name__ == "__main__":
    main()
