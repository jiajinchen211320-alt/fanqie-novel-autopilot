#!/usr/bin/env python3
"""
Validate chapters against zero-AI (deai-check.mjs == 0), zero-drift forbidden words,
subtitle length (<= 24 chars), and markdown hygiene, then stage a clean JSON batch
for the browser subagent (avoids .docx host upload prompts on Fanqie Writer).

Examples:
  # Stage brand-new chapters Ch 74..81 for publishing into a volume:
  python3 stage_fanqie_batch.py \
    --book-id <BOOK_ID> \
    --chapters-dir "/path/to/精修稿" \
    --range 74..81 \
    --mode publish \
    --volume "第二卷：新篇章" \
    --forbidden "量子,仪表盘,数据流,光年,维度,熵海,嘉靖,万历,永和,新人物" \
    --out "<ArtifactDir>/browser_sandbox/references/batch_new.json"

  # Stage existing chapters for live overwriting (requires JSON slot map {"1": "item_id", ...}):
  python3 stage_fanqie_batch.py \
    --book-id <BOOK_ID> \
    --chapters-dir "/path/to/精修稿" \
    --range 1..10 \
    --mode edit \
    --slot-map slots.json \
    --out "<ArtifactDir>/browser_sandbox/references/batch_edit.json"
"""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
DEAI_SCRIPT = SKILL_ROOT / "scripts" / "deai-check.mjs"


def parse_range(spec: str):
    if ".." in spec:
        a, b = spec.split("..", 1)
        return list(range(int(a), int(b) + 1))
    return [int(x.strip()) for x in spec.split(",") if x.strip()]


def find_chapter_file(chapters_dir: Path, num: int) -> Path:
    candidates = [
        chapters_dir / f"第{num:03d}章.md",
        chapters_dir / f"第{num:02d}章.md",
        chapters_dir / f"第{num}章.md",
        chapters_dir / f"ch{num:03d}.md",
        chapters_dir / f"ch{num}.md",
    ]
    for c in candidates:
        if c.exists():
            return c
    raise FileNotFoundError(f"Chapter {num} not found in {chapters_dir} (tried {[c.name for c in candidates]})")


def check_deai(path: Path, cwd: Path):
    proc = subprocess.run(
        ["node", str(DEAI_SCRIPT), str(path)],
        cwd=str(cwd),
        capture_output=True,
        text=True,
    )
    out = proc.stdout + proc.stderr
    m = re.search(r"AI 腔指数\s*([0-9.]+)", out)
    if not m:
        raise RuntimeError(f"deai-check failed on {path}:\n{out}")
    score = float(m.group(1))
    return score, out


def main():
    ap = argparse.ArgumentParser(description="Validate & stage Fanqie Writer chapter JSON batch")
    ap.add_argument("--book-id", required=True, help="Fanqie Book ID")
    ap.add_argument("--chapters-dir", required=True, help="Directory containing chapter .md files")
    ap.add_argument("--range", required=True, help="Chapter range, e.g. 74..81 or 1,2,3")
    ap.add_argument("--mode", choices=["publish", "edit"], default="publish")
    ap.add_argument("--slot-map", help="JSON mapping chapter_num -> item_id (required for --mode edit)")
    ap.add_argument("--volume", default="", help="Optional volume name for new chapters")
    ap.add_argument("--forbidden", default="", help="Comma-separated forbidden anti-drift words")
    ap.add_argument("--max-ai", type=float, default=0.0, help="Maximum allowed AI flavor index (default 0.0)")
    ap.add_argument("--min-chars", type=int, default=1500, help="Minimum body character count warning threshold")
    ap.add_argument("--skip-deai", action="store_true", help="Skip deai-check.mjs (not recommended)")
    ap.add_argument("--out", required=True, help="Output JSON path (ideally under browser_sandbox/references/)")
    args = ap.parse_args()

    chapters_dir = Path(args.chapters_dir).resolve()
    project_cwd = chapters_dir.parent if (chapters_dir.parent / "设定").exists() else SKILL_ROOT
    nums = parse_range(args.range)
    forbidden = [w.strip() for w in args.forbidden.split(",") if w.strip()]

    slot_map = {}
    if args.mode == "edit":
        if not args.slot_map:
            sys.exit("ERROR: --slot-map is required when --mode edit")
        slot_map = {int(k): str(v) for k, v in json.loads(Path(args.slot_map).read_text(encoding="utf-8")).items()}

    entries = []
    errors = []
    total_chars = 0

    for num in nums:
        p = find_chapter_file(chapters_dir, num)
        text = p.read_text(encoding="utf-8").strip()
        lines = text.splitlines()
        if not lines:
            errors.append(f"Ch {num}: empty file {p}")
            continue

        m = re.match(r"^#\s*第\d+章\s+(.+)$", lines[0].strip())
        if not m:
            errors.append(f"Ch {num}: invalid header '{lines[0]}' (expected '# 第{num}章 <副标题>')")
            continue

        subtitle = m.group(1).strip()
        if len(subtitle) > 24:
            errors.append(f"Ch {num}: subtitle too long ({len(subtitle)} > 24): '{subtitle}'")

        body_lines = [ln.strip() for ln in lines[1:] if ln.strip()]
        body = "\n".join(body_lines)

        if "**" in body or "##" in body:
            errors.append(f"Ch {num}: markdown residue (** or ##) found in body")

        for w in forbidden:
            if w in text:
                errors.append(f"Ch {num}: forbidden drift word '{w}' found in {p.name}")

        if not args.skip_deai:
            score, raw = check_deai(p, project_cwd)
            if score > args.max_ai:
                errors.append(f"Ch {num}: AI 腔指数 {score} > {args.max_ai}\n{raw}")

        char_count = len(re.sub(r"\s+", "", body))
        total_chars += char_count
        if char_count < args.min_chars:
            print(f"WARNING: Ch {num} has only {char_count} chars (< {args.min_chars})")

        item = {
            "chapter_num": num,
            "subtitle": subtitle,
            "body": body,
        }
        if args.mode == "edit":
            if num not in slot_map:
                errors.append(f"Ch {num}: missing item_id in --slot-map")
                continue
            item["item_id"] = slot_map[num]
        entries.append(item)

    if errors:
        print("=== VALIDATION FAILED ===", file=sys.stderr)
        for e in errors:
            print(" -", e, file=sys.stderr)
        sys.exit(1)

    payload = {"book_id": str(args.book_id)}
    if args.volume:
        payload["volume_name"] = args.volume
    key = "chapters_to_edit" if args.mode == "edit" else "chapters_to_publish"
    payload[key] = entries

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"OK: Staged {len(entries)} chapters ({total_chars:,} chars, AI<= {args.max_ai}) -> {out_path}")
    for it in entries:
        extra = f" ({it['item_id']})" if "item_id" in it else ""
        cc = len(re.sub(r"\s+", "", it["body"]))
        print(f"  Ch {it['chapter_num']}{extra}: {it['subtitle']} [{cc} chars]")


if __name__ == "__main__":
    main()
