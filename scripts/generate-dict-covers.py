#!/usr/bin/env python3
"""Generate self-hosted SVG covers for all word dictionaries.

The official word list has `cover: null`, so cards look plain. This script
creates one 300x420 editorial-style SVG cover per dictionary, grouped by
category palette, and writes the cover path back into the list JSON.

Usage:
  python3 scripts/generate-dict-covers.py
  python3 scripts/generate-dict-covers.py --list public/list/word.json --out public/imgs/covers/dicts
"""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
from xml.sax.saxutils import escape

VIEW_W = 300
VIEW_H = 420
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', 'Noto Sans SC', sans-serif"

# (start, middle, end, accent) — deep enough for white text contrast.
CATEGORY_PALETTES: dict[str, list[tuple[str, str, str, str]]] = {
    "中国考试": [
        ("#450A0A", "#991B1B", "#EA580C", "#FDE68A"),
        ("#431407", "#9A3412", "#F59E0B", "#FFEDD5"),
        ("#4C0519", "#9F1239", "#FB7185", "#FFE4E6"),
        ("#3B0764", "#6D28D9", "#C084FC", "#F3E8FF"),
    ],
    "国际考试": [
        ("#172554", "#1E40AF", "#60A5FA", "#DBEAFE"),
        ("#1E1B4B", "#3730A3", "#818CF8", "#E0E7FF"),
        ("#2E1065", "#5B21B6", "#A78BFA", "#EDE9FE"),
        ("#083344", "#0E7490", "#22D3EE", "#CFFAFE"),
    ],
    "青少年英语": [
        ("#022C22", "#065F46", "#34D399", "#D1FAE5"),
        ("#042F2E", "#0F766E", "#2DD4BF", "#CCFBF1"),
        ("#082F49", "#075985", "#38BDF8", "#E0F2FE"),
        ("#1A2E05", "#3F6212", "#A3E635", "#ECFCCB"),
    ],
    "代码练习": [
        ("#020617", "#0F172A", "#0E7490", "#22D3EE"),
        ("#0B1120", "#1E293B", "#334155", "#A3E635"),
    ],
}

TAG_PALETTE_HINT: dict[str, int] = {
    "大学英语": 0,
    "考研": 2,
    "PET": 1,
    "自考英语二": 1,
    "IELTS": 0,
    "TOEFL": 0,
    "GRE": 2,
    "GMAT": 1,
    "SAT": 0,
    "KET": 3,
    "BEC": 3,
    "PTE": 3,
    "TOEIC": 3,
    "CEFR": 3,
    "牛津版": 0,
    "新概念英语": 0,
    "人教版": 2,
    "外研版": 0,
    "上海版": 3,
    "译林版": 1,
    "北师大": 2,
    "冀教版": 1,
}

CATEGORY_ICONS = {
    "中国考试": '<path d="M3 9.5 12 5l9 4.5-9 4.5-9-4.5Zm3.2 3.2v4.6c0 1.7 2.6 3.2 5.8 3.2s5.8-1.5 5.8-3.2v-4.6L12 15.8 6.2 12.7Zm13.3-.7v4.2" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>',
    "国际考试": '<circle cx="12" cy="12" r="8.2" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M3.8 12h16.4M12 3.8c2.5 2.3 3.8 5.1 3.8 8.2s-1.3 5.9-3.8 8.2c-2.5-2.3-3.8-5.1-3.8-8.2s1.3-5.9 3.8-8.2Z" fill="none" stroke="currentColor" stroke-width="1.7"/>',
    "青少年英语": '<path d="m12 3.2 2.3 5.1 5.5.6-4.1 3.7 1.2 5.4L12 15.2 7.1 18l1.2-5.4-4.1-3.7 5.5-.6L12 3.2Z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/><path d="M18.5 15.5v3.2M17 17.1h3M5.2 5.8v2.4M4 7h2.4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>',
    "代码练习": '<path d="m8.2 7.2-4.4 4.8 4.4 4.8M15.8 7.2l4.4 4.8-4.4 4.8M13.4 5.5l-2.8 13" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
}

SPECIAL_ICONS = {
    "bookmark": '<path d="M7 4.5h10a1 1 0 0 1 1 1v14.2l-6-3.6-6 3.6V5.5a1 1 0 0 1 1-1Z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/>',
    "review": '<path d="M19 12a7 7 0 1 1-2.05-4.95M19 4.8v4.2h-4.2" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/><path d="M12 8.2v4.4M12 15.6h.01" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
    "check": '<circle cx="12" cy="12" r="8.2" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="m8.2 12.2 2.6 2.6 5-5.4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
    "custom": '<path d="M5 5.5A1.5 1.5 0 0 1 6.5 4H19v14.5H6.5A1.5 1.5 0 0 0 5 20V5.5Zm0 12A1.5 1.5 0 0 1 6.5 16H19M12 8v4.5M9.8 10.2h4.4" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>',
}

# Covers for built-in virtual dictionaries and user-created dictionaries.
SPECIAL_COVERS = [
    {
        "file": "system-collect.svg",
        "name": "收藏",
        "tag": "内置",
        "count": "COLLECT",
        "icon": "bookmark",
        "palette": ("#172554", "#3730A3", "#6366F1", "#DBEAFE"),
    },
    {
        "file": "system-wrong.svg",
        "name": "错词",
        "tag": "内置",
        "count": "REVIEW",
        "icon": "review",
        "palette": ("#4C0519", "#9F1239", "#F43F5E", "#FFE4E6"),
    },
    {
        "file": "system-known.svg",
        "name": "已掌握",
        "tag": "内置",
        "count": "MASTERED",
        "icon": "check",
        "palette": ("#022C22", "#047857", "#10B981", "#D1FAE5"),
    },
    {
        "file": "system-article-collect.svg",
        "name": "收藏",
        "tag": "内置",
        "count": "ARTICLES",
        "icon": "bookmark",
        "palette": ("#431407", "#9A3412", "#F59E0B", "#FFEDD5"),
    },
    {
        "file": "custom.svg",
        "name": "个人词典",
        "tag": "个人",
        "count": "CUSTOM",
        "icon": "custom",
        "palette": ("#1E1B4B", "#5B21B6", "#8B5CF6", "#EDE9FE"),
    },
    {
        "file": "default.svg",
        "name": "词典",
        "tag": "词库",
        "count": "WORD LIST",
        "icon": "bookmark",
        "palette": ("#0B1120", "#1E293B", "#0E7490", "#22D3EE"),
    },
]


def text_width(text: str, size: float) -> float:
    total = 0.0
    for ch in text:
        if ch.isspace():
            total += size * 0.3
        elif ord(ch) > 0x2E80:
            total += size
        elif ch in "ilI1.,:;'|!":
            total += size * 0.32
        elif ch in "mwMW@":
            total += size * 0.85
        elif ch.isupper():
            total += size * 0.68
        else:
            total += size * 0.56
    return total


def tokenize(text: str) -> list[str]:
    # Keep Latin words and bracketed groups together; split CJK per character;
    # attach trailing punctuation and -1 suffixes to the previous token.
    raw = re.findall(
        r"[（(][^）)]{1,18}[）)]|[A-Za-z0-9]+(?:[-_'.][A-Za-z0-9]+)*|-\d+|\s+|.",
        text.strip(),
    )
    tokens: list[str] = []
    for token in raw:
        if token.isspace():
            tokens.append(" ")
        elif tokens and token in ",.;:!?)]}，。；：！？）】》":
            tokens[-1] += token
        else:
            tokens.append(token)
    return tokens


def wrap_title(text: str, max_width: float, size: float) -> list[str]:
    tokens = tokenize(text)
    lines: list[str] = []
    current = ""
    for token in tokens:
        if token == " " and not current:
            continue
        candidate = current + token
        if text_width(candidate, size) <= max_width:
            current = candidate
            continue
        if current.strip():
            lines.append(current.rstrip())
            current = ""
        if token == " ":
            continue
        if text_width(token, size) <= max_width:
            current = token
        else:
            # Hard split very long tokens.
            piece = ""
            for ch in token:
                if piece and text_width(piece + ch, size) > max_width:
                    lines.append(piece)
                    piece = ch
                else:
                    piece += ch
            current = piece
    if current.strip():
        lines.append(current.rstrip())
    return lines


def fit_title(name: str, max_width: float = 244) -> tuple[float, list[str]]:
    # Prefer a single line when the name fits without getting too small.
    for size in (42, 40, 38, 36, 34, 32, 30):
        if text_width(name, size) <= max_width:
            return size, [name]
    for size in (42, 38, 34, 30, 27, 24, 22, 20, 18):
        lines = wrap_title(name, max_width, size)
        if not all(text_width(line, size) <= max_width for line in lines):
            continue
        if len(lines) == 1 and size >= 28:
            return size, lines
        if len(lines) == 2 and size >= 24:
            return size, lines
        if len(lines) <= 3 and size <= 24:
            return size, lines
    size = 18
    lines = wrap_title(name, max_width, size)[:3]
    if len(wrap_title(name, max_width, size)) > 3 and lines:
        lines[-1] = lines[-1][:-1] + "…"
    return size, lines


def pick_palette(item: dict) -> tuple[str, str, str, str]:
    category = item.get("category") or "中国考试"
    palettes = CATEGORY_PALETTES.get(category, CATEGORY_PALETTES["中国考试"])
    tags = item.get("tags") or []
    hint = next((TAG_PALETTE_HINT[tag] for tag in tags if tag in TAG_PALETTE_HINT), None)
    if hint is None:
        digest = hashlib.md5(str(item.get("id", "")).encode()).hexdigest()
        hint = int(digest[:2], 16) % len(palettes)
    # Vary within the category while keeping the tag family recognizable.
    digest = hashlib.md5(f"{item.get('id')}-{item.get('enName')}".encode()).hexdigest()
    idx = (hint + int(digest[2:4], 16) % 2) % len(palettes)
    return palettes[idx]


def background_motif(category: str, accent: str, seed: int) -> str:
    a = accent
    if category == "国际考试":
        return f"""
  <g transform="translate(228 300)" opacity="0.13">
    <circle r="118" fill="none" stroke="{a}" stroke-width="2"/>
    <ellipse rx="118" ry="48" fill="none" stroke="{a}" stroke-width="2"/>
    <ellipse rx="48" ry="118" fill="none" stroke="{a}" stroke-width="2"/>
    <path d="M110 300h236M228 182v236" stroke="{a}" stroke-width="2"/>
  </g>"""
    if category == "青少年英语":
        stars = [
            (236, 300, 26),
            (64, 340, 16),
            (270, 380, 12),
            (44, 150, 10),
        ]
        out = []
        for i, (cx, cy, r) in enumerate(stars):
            rot = (seed + i * 37) % 45
            out.append(
                f'<path d="M0 -{r} L{r * 0.28:.1f} -{r * 0.28:.1f} L{r} 0 L{r * 0.28:.1f} {r * 0.28:.1f} L0 {r} '
                f'L-{r * 0.28:.1f} {r * 0.28:.1f} L-{r} 0 L-{r * 0.28:.1f} -{r * 0.28:.1f} Z" '
                f'transform="translate({cx} {cy}) rotate({rot})" fill="{a}" opacity="0.14"/>'
            )
        return "\n  " + "\n  ".join(out)
    if category == "代码练习":
        return f"""
  <g opacity="0.10" fill="none" stroke="{a}" stroke-width="2">
    <path d="M-20 120h340M-20 200h340M-20 280h340M-20 360h340"/>
    <path d="M60 -20v460M140 -20v460M220 -20v460"/>
  </g>
  <text x="282" y="392" text-anchor="end" font-family="{FONT}" font-size="132" font-weight="800" fill="{a}" opacity="0.10">&lt;/&gt;</text>"""
    if category == "个人":
        return f"""
  <g opacity="0.13" fill="none" stroke="{a}">
    <circle cx="236" cy="292" r="102" stroke-width="2"/>
    <circle cx="236" cy="292" r="72" stroke-width="1.5" stroke-dasharray="5 9"/>
    <path d="M20 350 140 200l140 150" stroke-width="2" stroke-linecap="round"/>
  </g>"""
    # 中国考试: certificate / seal rings
    return f"""
  <g opacity="0.14" fill="none" stroke="{a}">
    <circle cx="242" cy="286" r="108" stroke-width="2"/>
    <circle cx="242" cy="286" r="78" stroke-width="1.5" stroke-dasharray="4 8"/>
    <path d="M160 360h164M160 376h110" stroke-width="2" stroke-linecap="round"/>
  </g>"""


def build_svg(
    item: dict,
    *,
    icon_override: str | None = None,
    palette_override: tuple[str, str, str, str] | None = None,
    tag_override: str | None = None,
    count_override: str | None = None,
) -> str:
    name = str(item.get("name") or item.get("enName") or "Dictionary").strip()
    category = str(item.get("category") or "中国考试")
    tags = item.get("tags") or []
    tag = str(tag_override if tag_override is not None else (tags[0] if tags else category))
    length = item.get("length") or 0
    start, middle, end, accent = palette_override or pick_palette(item)
    digest = hashlib.md5(f"{item.get('id')}:{item.get('enName')}".encode()).hexdigest()
    seed = int(digest[:4], 16)

    size, lines = fit_title(name)
    line_height = size * 1.2
    block_height = line_height * len(lines)
    center_y = 210
    first_baseline = center_y - block_height / 2 + size * 0.86
    text_lines = []
    for i, line in enumerate(lines):
        y = first_baseline + i * line_height
        text_lines.append(
            f'<text x="30" y="{y:.1f}" font-family="{FONT}" font-size="{size}" font-weight="800" '
            f'fill="#FFFFFF" letter-spacing="-0.5">{escape(line)}</text>'
        )

    # Unique decorative circle placement.
    cx = 220 + (seed % 50)
    cy = 60 + ((seed >> 4) % 40)
    radius = 96 + ((seed >> 8) % 34)
    icon = icon_override or CATEGORY_ICONS.get(category, CATEGORY_ICONS["中国考试"])
    tag_text = escape(tag[:10])
    pill_width = min(150, 34 + text_width(tag, 17))
    count_text = count_override or (f"{length:,} WORDS" if isinstance(length, int) and length else "WORD LIST")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VIEW_W} {VIEW_H}" role="img" aria-label="{escape(name)} dictionary cover">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{start}"/>
      <stop offset="0.55" stop-color="{middle}"/>
      <stop offset="1" stop-color="{end}"/>
    </linearGradient>
    <radialGradient id="glow" cx="0.82" cy="0.12" r="0.85">
      <stop offset="0" stop-color="{accent}" stop-opacity="0.34"/>
      <stop offset="0.55" stop-color="{accent}" stop-opacity="0.06"/>
      <stop offset="1" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="dots" width="16" height="16" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1.1" fill="#FFFFFF" opacity="0.10"/>
    </pattern>
  </defs>
  <rect width="{VIEW_W}" height="{VIEW_H}" fill="url(#bg)"/>
  <rect width="{VIEW_W}" height="{VIEW_H}" fill="url(#glow)"/>
  <circle cx="{cx}" cy="{cy}" r="{radius}" fill="{accent}" opacity="0.10"/>
  <circle cx="{cx}" cy="{cy}" r="{radius - 22}" fill="none" stroke="{accent}" stroke-width="1.5" opacity="0.22"/>
  {background_motif(category, accent, seed)}
  <rect width="{VIEW_W}" height="{VIEW_H}" fill="url(#dots)" opacity="0.55"/>
  <rect x="0" y="0" width="6" height="{VIEW_H}" fill="{accent}" opacity="0.85"/>

  <g>
    <rect x="30" y="28" width="{pill_width:.1f}" height="34" rx="17" fill="#FFFFFF" fill-opacity="0.16" stroke="#FFFFFF" stroke-opacity="0.28"/>
    <text x="46" y="50" font-family="{FONT}" font-size="17" font-weight="600" fill="#FFFFFF">{tag_text}</text>
  </g>
  <g transform="translate(258 48)">
    <circle r="27" fill="#FFFFFF" fill-opacity="0.14" stroke="#FFFFFF" stroke-opacity="0.25"/>
    <g transform="translate(-12 -12) scale(1)" color="{accent}">{icon}</g>
  </g>

  <g>
    {"".join(text_lines)}
  </g>

  <line x1="30" y1="352" x2="270" y2="352" stroke="#FFFFFF" stroke-opacity="0.28" stroke-width="1"/>
  <text x="30" y="384" font-family="{FONT}" font-size="13" font-weight="700" letter-spacing="2.4" fill="#FFFFFF" fill-opacity="0.82">TYPE WORDS</text>
  <text x="270" y="384" text-anchor="end" font-family="{FONT}" font-size="13" font-weight="700" letter-spacing="1.2" fill="#FFFFFF" fill-opacity="0.9">{escape(count_text)}</text>
</svg>
"""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--list", default="public/list/word.json")
    parser.add_argument("--out", default="public/imgs/covers/dicts")
    parser.add_argument("--no-update-list", action="store_true")
    args = parser.parse_args()

    list_path = pathlib.Path(args.list)
    out_dir = pathlib.Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    items = json.loads(list_path.read_text(encoding="utf-8"))

    for item in items:
        cover = f"/imgs/covers/dicts/{item['id']}.svg"
        item["cover"] = cover
        svg = build_svg(item)
        (out_dir / f"{item['id']}.svg").write_text(svg, encoding="utf-8")

    for spec in SPECIAL_COVERS:
        special_item = {
            "id": spec["file"].removesuffix(".svg"),
            "name": spec["name"],
            "enName": spec["file"],
            "category": "个人",
        }
        svg = build_svg(
            special_item,
            icon_override=SPECIAL_ICONS[spec["icon"]],
            palette_override=spec["palette"],
            tag_override=spec["tag"],
            count_override=spec["count"],
        )
        (out_dir / spec["file"]).write_text(svg, encoding="utf-8")

    if not args.no_update_list:
        list_path.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"generated {len(items)} dictionary covers + {len(SPECIAL_COVERS)} system covers -> {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
