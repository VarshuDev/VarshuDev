"""
VarshuDev // Portfolio README Studio Engine (v2 — Chromatic Depth Edition)
=========================================================================
Generates 44 self-hosted, animated, Light & Dark adaptive SVG cards with
multi-layer glassmorphism, specular rim lighting, 3D-layered UI mockups,
soft elevation shadows, live language composition bars, and real GitHub
REST API telemetry.

Zero external image services. Zero watermarks. Zero paywall.

Usage:
    py scripts/generate_portfolio.py
    py scripts/generate_portfolio.py --offline
"""

from __future__ import annotations

import argparse
import datetime
import html
import json
import math
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

# ─── CONFIG ────────────────────────────────────────────────────────────────────
USERNAME = "VarshuDev"
DISPLAY_NAME_FALLBACK = "Varshan Gowda"
HERO_ROLE = "Systems, Android & TypeScript Architect"
FEATURED_REPO = "A1Swaara"
GRID_REPOS = ["tapbot", "zen-pipe", "tinylink", "folio"]
MORE_REPOS = ["A1Swaara_apk", "easytest-ota", "sonicdrop"]

DESC_OVERRIDES: dict[str, str] = {
    "tapbot": (
        "Decentralized on-device Telegram bot runner, hardware commander & edge bot store."
    ),
    "zen-pipe": (
        "Composable TypeScript & Docker streaming workflow pipeline for resilient automation."
    ),
    "A1Swaara_apk": "Production Android APK & Windows desktop release hub for A1 Swaara.",
    "easytest-ota": "Lightweight over-the-air distribution & testing channel for mobile builds.",
    "sonicdrop": "Fast peer-to-peer browser media & audio sharing deployed on Vercel.",
}

# Language colors (brand hex, badge text, dark-text flag)
LANG_META: dict[str, tuple[str, str, bool]] = {
    "TypeScript": ("#3178C6", "TS", False),
    "JavaScript": ("#F7DF1E", "JS", True),
    "Kotlin": ("#7F52FF", "KT", False),
    "Python": ("#3776AB", "PY", False),
    "HTML": ("#E34F26", "HT", False),
    "CSS": ("#8B5CF6", "CS", False),
    "PLpgSQL": ("#336791", "PG", False),
    "Go": ("#00ADD8", "GO", False),
    "Rust": ("#DEA584", "RS", True),
    "C++": ("#00599C", "C+", False),
    "Shell": ("#22C55E", "SH", True),
    "Dockerfile": ("#2496ED", "DK", False),
}

# Built-in fallback snapshot captured from GitHub REST API (2026-12-30)
SNAPSHOT_USER: dict[str, Any] = {
    "login": "VarshuDev",
    "name": "Varshan Gowda",
    "bio": None,
    "location": "192.168.1.0",
    "public_repos": 14,
    "followers": 324,
}

SNAPSHOT_TOTAL_STARS = 13

SNAPSHOT_REPOS: dict[str, dict[str, Any]] = {
    "A1Swaara": {
        "name": "A1Swaara",
        "full_name": "VarshuDev/A1Swaara",
        "description": (
            "High-performance sovereign music streaming & studio equalizer suite for "
            "Android and Windows PC. 320 kbps lossless audio, zero ads, synced lyrics, "
            "and offline playback."
        ),
        "stargazers_count": 4,
        "language": "Kotlin",
        "languages": {
            "Kotlin": 3453403,
            "HTML": 100593,
            "CSS": 33402,
            "JavaScript": 29302,
            "PLpgSQL": 15300,
            "Python": 15279,
            "Shell": 5699,
        },
        "topics": [
            "android",
            "audio-streaming",
            "equaliser",
            "exoplayer",
            "jetpack-compose",
            "kotlin",
            "lossless-audio",
            "media3",
        ],
        "pushed_at": "2026-12-10T15:19:10Z",
    },
    "tapbot": {
        "name": "tapbot",
        "full_name": "VarshuDev/tapbot",
        "description": None,
        "stargazers_count": 2,
        "language": "Kotlin",
        "languages": {
            "Kotlin": 2019261,
            "TypeScript": 251977,
            "JavaScript": 115766,
            "HTML": 60589,
            "CSS": 53978,
        },
        "topics": [],
        "pushed_at": "2026-11-27T08:29:54Z",
    },
    "zen-pipe": {
        "name": "zen-pipe",
        "full_name": "VarshuDev/zen-pipe",
        "description": None,
        "stargazers_count": 1,
        "language": "TypeScript",
        "languages": {
            "TypeScript": 584417,
            "JavaScript": 147735,
            "HTML": 68785,
            "CSS": 61731,
            "Dockerfile": 897,
        },
        "topics": [],
        "pushed_at": "2026-11-30T13:43:57Z",
    },
    "tinylink": {
        "name": "tinylink",
        "full_name": "VarshuDev/tinylink",
        "description": (
            "Self-hosted edge URL shortener, SVG/PNG QR studio, and click analytics "
            "built on Cloudflare Workers + KV."
        ),
        "stargazers_count": 1,
        "language": "TypeScript",
        "languages": {"TypeScript": 926698, "JavaScript": 2978},
        "topics": ["cloudflare-kv", "cloudflare-workers", "pwa", "qr-code", "typescript"],
        "pushed_at": "2026-12-24T09:24:26Z",
    },
    "folio": {
        "name": "folio",
        "full_name": "VarshuDev/folio",
        "description": (
            "Next.js 16 portfolio studio & publishing engine with 22 handcrafted themes, "
            "AI copy assistance, privacy analytics, code export, and 1-click Vercel deploy."
        ),
        "stargazers_count": 1,
        "language": "TypeScript",
        "languages": {
            "TypeScript": 1589228,
            "CSS": 384667,
            "JavaScript": 279487,
            "HTML": 241119,
            "PLpgSQL": 2523,
        },
        "topics": [
            "ai",
            "analytics",
            "cms",
            "code-export",
            "nextjs",
            "react",
            "supabase",
            "themes",
            "vercel",
        ],
        "pushed_at": "2026-12-05T01:51:01Z",
    },
    "A1Swaara_apk": {
        "name": "A1Swaara_apk",
        "full_name": "VarshuDev/A1Swaara_apk",
        "description": None,
        "stargazers_count": 1,
        "language": None,
        "languages": {},
        "topics": [],
        "pushed_at": "2026-12-17T12:24:19Z",
    },
    "easytest-ota": {
        "name": "easytest-ota",
        "full_name": "VarshuDev/easytest-ota",
        "description": None,
        "stargazers_count": 0,
        "language": None,
        "languages": {},
        "topics": [],
        "pushed_at": "2026-12-29T14:07:14Z",
    },
    "sonicdrop": {
        "name": "sonicdrop",
        "full_name": "VarshuDev/sonicdrop",
        "description": None,
        "stargazers_count": 0,
        "language": "TypeScript",
        "languages": {"TypeScript": 244209, "CSS": 35057, "JavaScript": 14364, "HTML": 1044},
        "topics": [],
        "pushed_at": "2026-12-19T04:05:42Z",
    },
}

FONT_5X7: dict[str, list[str]] = {
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    " ": ["00", "00", "00", "00", "00", "00", "00"],
}

FONT_SANS = (
    "-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, 'Helvetica Neue', "
    "Helvetica, Arial, sans-serif"
)
FONT_MONO = (
    "'JetBrains Mono', ui-monospace, SFMono-Regular, 'SF Mono', Menlo, "
    "Consolas, 'Liberation Mono', monospace"
)

OCTOCAT_PATH = (
    "M8 0c4.42 0 8 3.58 8 8a8.013 8.013 0 0 1-5.45 7.59c-.4.08-.55-.17-.55-.38 "
    "0-.27.01-1.13.01-2.2 0-.75-.25-1.23-.54-1.48 1.78-.2 3.65-.88 3.65-3.95 "
    "0-.88-.31-1.59-.82-2.15.08-.2.36-1.02-.08-2.12 0 0-.67-.22-2.2.82-.64-.18-"
    "1.32-.27-2-.27-.68 0-1.36.09-2 .27-1.53-1.03-2.2-.82-2.2-.82-.44 1.1-.16 "
    "1.92-.08 2.12-.51.56-.82 1.28-.82 2.15 0 3.06 1.86 3.75 3.64 3.95-.23.2-"
    ".44.55-.51 1.07-.46.21-1.61.55-2.33-.66-.15-.24-.6-.83-1.23-.82-.67.01-"
    ".27.38.01.53.34.19.73.9.82 1.13.16.45.68 1.31 2.69.94 0 .67.01 1.3.01 "
    "1.49 0 .21-.15.45-.55.38A7.995 7.995 0 0 1 0 8c0-4.42 3.58-8 8-8Z"
)

STAR_PATH = (
    "M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279"
    "l-3.046 2.97.719 4.192a.751.751 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75."
    "75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611"
    "L7.327.668A.75.75 0 0 1 8 .25Z"
)

# ─── DESIGN TOKENS ─────────────────────────────────────────────────────────────
def palette(mode: str) -> dict[str, Any]:
    if mode == "light":
        return {
            "card_a": "#ffffff",
            "card_b": "#f6f8fb",
            "surface_2": "#f1f5f9",
            "surface_3": "#e8edf4",
            "rim_a": "#ffffff",
            "rim_b": "#d0d7e2",
            "rim_c": "#b8c2d1",
            "hairline": "#e2e8f0",
            "inner_hi": "#ffffff",
            "inner_hi_op": 0.9,
            "shadow": "#0f172a",
            "shadow_op": 0.08,
            "text": "#0f172a",
            "text_2": "#334155",
            "muted": "#64748b",
            "subtle": "#64748b",
            "grid": "#cbd5e1",
            "grid_op": 0.35,
            "star": "#d97706",
            "star_bg": "#fef3c7",
            "star_bd": "#fde68a",
            "star_txt": "#92400e",
            "gh_fill": "#0f172a",
            "chip_bg": "#f1f5f9",
            "chip_bd": "#d8e0ec",
            "chip_txt": "#334155",
            "pill_a": "#1e293b",
            "pill_b": "#0f172a",
            "pill_txt": "#ffffff",
            "pill_icon": "#ffffff",
            "pill_rim": "#475569",
            "icon_bg": "#e2e8f0",
            "track": "#e2e8f0",
            "eyebrow": "#4f46e5",
            "glow_1": "#818cf8",
            "glow_2": "#38bdf8",
            "glow_3": "#fb7185",
            "glow_op": 0.14,
            "dot_op_min": 0.08,
            "dot_op_max": 0.34,
            "dot_a": "#4f46e5",
            "dot_b": "#0284c7",
            "dot_c": "#0f172a",
            "accent_grad_a": "#4f46e5",
            "accent_grad_b": "#0891b2",
            "accent_grad_c": "#e11d48",
            "name_a": "#0f172a",
            "name_b": "#334155",
        }
    return {
        "card_a": "#111622",
        "card_b": "#0b0e16",
        "surface_2": "#161c2a",
        "surface_3": "#1d2436",
        "rim_a": "#475569",
        "rim_b": "#1e293b",
        "rim_c": "#0f172a",
        "hairline": "#1e2638",
        "inner_hi": "#ffffff",
        "inner_hi_op": 0.08,
        "shadow": "#000000",
        "shadow_op": 0.45,
        "text": "#f8fafc",
        "text_2": "#cbd5e1",
        "muted": "#8b98ae",
        "subtle": "#64748b",
        "grid": "#334155",
        "grid_op": 0.24,
        "star": "#fbbf24",
        "star_bg": "#2b2108",
        "star_bd": "#5c4209",
        "star_txt": "#fde68a",
        "gh_fill": "#f8fafc",
        "chip_bg": "#151b29",
        "chip_bd": "#28324a",
        "chip_txt": "#cbd5e1",
        "pill_a": "#242e44",
        "pill_b": "#111726",
        "pill_txt": "#f8fafc",
        "pill_icon": "#f8fafc",
        "pill_rim": "#4f6084",
        "icon_bg": "#1f293d",
        "track": "#1a2234",
        "eyebrow": "#818cf8",
        "glow_1": "#6366f1",
        "glow_2": "#06b6d4",
        "glow_3": "#f43f5e",
        "glow_op": 0.26,
        "dot_op_min": 0.14,
        "dot_op_max": 0.85,
        "dot_a": "#a5b4fc",
        "dot_b": "#38bdf8",
        "dot_c": "#f8fafc",
        "accent_grad_a": "#818cf8",
        "accent_grad_b": "#22d3ee",
        "accent_grad_c": "#fb7185",
        "name_a": "#ffffff",
        "name_b": "#cbd5e1",
    }


# ─── HELPERS ───────────────────────────────────────────────────────────────────
def esc(text: str) -> str:
    return html.escape(text, quote=True)


def wrap_text(text: str, max_chars: int, max_lines: int) -> list[str]:
    words = text.strip().split()
    if not words:
        return []
    lines: list[str] = []
    cur = words[0]
    for w in words[1:]:
        if len(cur) + 1 + len(w) <= max_chars:
            cur += " " + w
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        if len(last) > max_chars - 1:
            trimmed = last[: max_chars - 1]
            if " " in trimmed:
                last = trimmed.rsplit(" ", 1)[0]
            else:
                last = trimmed
        last = last.rstrip(" ,.;:-")
        if not last.endswith("…"):
            last += "…"
        lines[-1] = last
    return lines


def format_push_date(iso_str: str) -> str:
    try:
        dt = datetime.datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        return dt.strftime("%b %d, %Y").replace(" 0", " ")
    except Exception:
        return "Recently"


def format_short_date(iso_str: str) -> str:
    try:
        dt = datetime.datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        return dt.strftime("%b %Y")
    except Exception:
        return "Active"


def top_rounded_path(x: float, y: float, w: float, h: float, r: float) -> str:
    return (
        f"M {x + r},{y} H {x + w - r} A {r},{r} 0 0 1 {x + w},{y + r} "
        f"V {y + h} H {x} V {y + r} A {r},{r} 0 0 1 {x + r},{y} Z"
    )


def lang_color(lang: str | None) -> str:
    if lang and lang in LANG_META:
        return LANG_META[lang][0]
    return "#64748b"


def lang_badge_svg(lang: str | None, x: float, y: float, size: float, mode: str) -> str:
    """Sculpted glossy icon medallion with subtle inner top specular highlight."""
    p = palette(mode)
    r = round(size * 0.28, 1)
    if lang and lang in LANG_META:
        bg, code, dark_txt = LANG_META[lang]
        fg = "#0f172a" if dark_txt else "#ffffff"
        fs = round(size * 0.42, 1)
        ty = round(y + size * 0.65, 1)
        hi_op = 0.28 if not dark_txt else 0.45
        return (
            f'<g>'
            f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{r}" fill="{bg}"/>'
            f'<rect x="{x}" y="{y}" width="{size}" height="{size / 2:.1f}" rx="{r}" fill="#ffffff" fill-opacity="{hi_op:.2f}"/>'
            f'<rect x="{x + 0.5}" y="{y + 0.5}" width="{size - 1}" height="{size - 1}" rx="{max(1, r - 0.5)}" fill="none" stroke="#ffffff" stroke-opacity="0.24" stroke-width="1"/>'
            f'<text x="{x + size / 2}" y="{ty}" text-anchor="middle" '
            f'font-family="{FONT_SANS}" font-size="{fs}" font-weight="800" fill="{fg}">{esc(code)}</text>'
            f'</g>'
        )
    scale = (size * 0.6) / 16.0
    ox = x + (size - 16 * scale) / 2
    oy = y + (size - 16 * scale) / 2
    return (
        f'<g>'
        f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{r}" fill="{p["icon_bg"]}" stroke="{p["chip_bd"]}" stroke-width="1"/>'
        f'<g transform="translate({ox:.2f},{oy:.2f}) scale({scale:.3f})">'
        f'<path d="{OCTOCAT_PATH}" fill="{p["gh_fill"]}"/></g>'
        f'</g>'
    )


def star_icon(x: float, y: float, size: float, color: str) -> str:
    scale = size / 16.0
    return (
        f'<g transform="translate({x:.2f},{y:.2f}) scale({scale:.3f})">'
        f'<path d="{STAR_PATH}" fill="{color}"/></g>'
    )


def lang_mini_bar(
    langs: dict[str, int], x: float, y: float, w: float, h: float, mode: str, uid: str
) -> str:
    """Crisp proportional segmented language bar inside card footers."""
    p = palette(mode)
    total = sum(langs.values())
    if total <= 0:
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2:.1f}" fill="{p["track"]}"/>'
    items = sorted(langs.items(), key=lambda kv: -kv[1])[:5]
    segs = []
    cur_x = x
    for idx, (lname, val) in enumerate(items):
        sw = (val / total) * w if idx < len(items) - 1 else (x + w - cur_x)
        if sw < 2:
            continue
        segs.append(
            f'<rect x="{cur_x:.1f}" y="{y}" width="{sw:.1f}" height="{h}" fill="{lang_color(lname)}"/>'
        )
        cur_x += sw
    return (
        f'<clipPath id="{uid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2:.1f}"/></clipPath>'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2:.1f}" fill="{p["track"]}"/>'
        f'<g clip-path="url(#{uid})">{"".join(segs)}</g>'
    )


def repo_desc(repo: dict[str, Any]) -> str:
    name = repo["name"]
    return (repo.get("description") or DESC_OVERRIDES.get(name) or repo["full_name"]).strip()


def primary_lang_share(repo: dict[str, Any]) -> str:
    langs = repo.get("languages") or {}
    total = sum(langs.values())
    primary = repo.get("language")
    if total > 0 and primary and primary in langs:
        pct = round(langs[primary] * 100 / total)
        return f"{pct}% of codebase"
    return "main language"


def card_defs_common(p: dict[str, Any], prefix: str) -> str:
    return f"""
  <linearGradient id="{prefix}CardBg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{p['card_a']}"/>
    <stop offset="100%" stop-color="{p['card_b']}"/>
  </linearGradient>
  <linearGradient id="{prefix}Rim" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{p['rim_a']}" stop-opacity="0.95"/>
    <stop offset="45%" stop-color="{p['rim_b']}" stop-opacity="0.8"/>
    <stop offset="100%" stop-color="{p['rim_c']}" stop-opacity="0.9"/>
  </linearGradient>
  <linearGradient id="{prefix}Accent" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{p['accent_grad_a']}"/>
    <stop offset="50%" stop-color="{p['accent_grad_b']}"/>
    <stop offset="100%" stop-color="{p['accent_grad_c']}"/>
  </linearGradient>
  <filter id="{prefix}Sh" x="-12%" y="-18%" width="124%" height="145%">
    <feDropShadow dx="0" dy="8" stdDeviation="10" flood-color="{p['shadow']}" flood-opacity="{p['shadow_op']}"/>
  </filter>"""


def svg_wrap(w: int, h: int, title: str, css: str, defs: str, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">\n'
        f"<title>{esc(title)}</title>\n"
        f"<defs>\n{defs}\n</defs>\n"
        f"<style>\n{css}\n</style>\n"
        f"{body}\n"
        f"</svg>\n"
    )


# ─── DATA FETCHING ─────────────────────────────────────────────────────────────
def gh_get(url: str, token: str | None) -> Any:
    base_headers = {
        "User-Agent": "VarshuDev-Portfolio-Studio-v2",
        "Accept": "application/vnd.github+json",
    }
    if token:
        headers = {**base_headers, "Authorization": f"Bearer {token}"}
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=15) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code != 401:
                raise
    req = urllib.request.Request(url, headers=base_headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def load_data(offline: bool) -> tuple[dict[str, Any], dict[str, dict[str, Any]], int]:
    if offline:
        print("  [mode] Offline snapshot")
        return SNAPSHOT_USER, SNAPSHOT_REPOS, SNAPSHOT_TOTAL_STARS

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    user = dict(SNAPSHOT_USER)
    repos: dict[str, dict[str, Any]] = {k: dict(v) for k, v in SNAPSHOT_REPOS.items()}
    total_stars = SNAPSHOT_TOTAL_STARS

    try:
        live_user = gh_get(f"https://api.github.com/users/{USERNAME}", token)
        user.update(live_user)
        all_repos = gh_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100", token)
        if isinstance(all_repos, list):
            total_stars = sum(
                int(r.get("stargazers_count", 0)) for r in all_repos if not r.get("fork")
            )
            by_name = {r["name"]: r for r in all_repos}
        else:
            by_name = {}

        needed = [FEATURED_REPO, *GRID_REPOS, *MORE_REPOS]
        for rname in needed:
            try:
                rd = by_name.get(rname) or gh_get(
                    f"https://api.github.com/repos/{USERNAME}/{rname}", token
                )
                try:
                    langs = gh_get(rd["languages_url"], token)
                except Exception:
                    langs = SNAPSHOT_REPOS.get(rname, {}).get("languages", {})
                repos[rname] = {
                    "name": rd["name"],
                    "full_name": rd["full_name"],
                    "description": rd.get("description"),
                    "stargazers_count": rd.get("stargazers_count", 0),
                    "language": rd.get("language"),
                    "languages": langs,
                    "topics": rd.get("topics", []),
                    "pushed_at": rd.get("pushed_at", ""),
                }
            except Exception as e:
                print(f"  [warn] Using snapshot for {rname}: {e}")
        print(f"  [live] Fetched profile + {len(needed)} repos (total stars: {total_stars})")
    except (urllib.error.URLError, TimeoutError, Exception) as e:
        print(f"  [warn] GitHub API unavailable ({e}); using built-in snapshot")

    return user, repos, total_stars


# ─── SVG GENERATORS ────────────────────────────────────────────────────────────
def render_hero(user: dict[str, Any], total_stars: int, mode: str) -> str:
    p = palette(mode)
    name = user.get("name") or DISPLAY_NAME_FALLBACK
    location = user.get("location") or "Earth"
    followers = int(user.get("followers", 0))
    pub_repos = max(0, int(user.get("public_repos", 0)) - 1)

    # Fine architectural background grid fading softly right
    grid_lines = []
    for gx in range(28, 892, 36):
        grid_lines.append(
            f'<line x1="{gx}" y1="12" x2="{gx}" y2="246" stroke="{p["grid"]}" stroke-opacity="{p["grid_op"] * 0.55:.2f}" stroke-width="1"/>'
        )
    for gy in range(24, 246, 36):
        grid_lines.append(
            f'<line x1="8" y1="{gy}" x2="892" y2="{gy}" stroke="{p["grid"]}" stroke-opacity="{p["grid_op"] * 0.55:.2f}" stroke-width="1"/>'
        )

    # 3D chromatic halftone wave matrix across right side (dual interference wave!)
    dots = []
    cols, rows = 23, 13
    for c in range(cols):
        cx = 440 + c * 19.8
        t = c / (cols - 1)
        w1 = 128 + 54 * math.sin(t * 2.55 - 0.45)
        w2 = 128 + 38 * math.cos(t * 3.1 + 0.8)
        for r in range(rows):
            cy = 22 + r * 17.6
            d1 = abs(cy - w1)
            d2 = abs(cy - w2)
            s1 = max(0.0, 1.0 - d1 / 92.0)
            s2 = max(0.0, 1.0 - d2 / 78.0) * 0.72
            strength = max(s1, s2) * (0.28 + 0.72 * t)
            if strength < 0.14:
                continue
            rad = 1.0 + strength * 5.2
            op = p["dot_op_min"] + strength * (p["dot_op_max"] - p["dot_op_min"])
            # Chromatic tint across the wave
            if s1 >= s2 and t > 0.35:
                fill = p["dot_b"] if (c + r) % 3 == 0 else p["dot_a"]
            elif s2 > s1:
                fill = p["dot_c"]
            else:
                fill = p["dot_c"]
            delay = -round(c * 0.17 + r * 0.09, 2)
            dots.append(
                f'<circle class="hdot" cx="{cx:.1f}" cy="{cy:.1f}" r="{rad:.2f}" '
                f'fill="{fill}" fill-opacity="{op:.2f}" style="animation-delay:{delay}s"/>'
            )

    # Subtle glowing halo ring on far right
    kpis = [
        (f"{pub_repos}", "REPOSITORIES", p["glow_2"]),
        (f"{followers}", "FOLLOWERS", p["glow_1"]),
        (f"{total_stars}", "STARS EARNED", p["star"]),
    ]
    kpi_svg = []
    kx = 42
    for val, lbl, dot_col in kpis:
        kw = 120
        kpi_svg.append(
            f'<g>'
            f'<rect x="{kx}" y="182" width="{kw}" height="48" rx="11" fill="{p["surface_2"]}" fill-opacity="0.78" stroke="{p["chip_bd"]}" stroke-width="1"/>'
            f'<line x1="{kx + 12}" y1="183" x2="{kx + kw - 12}" y2="183" stroke="{p["inner_hi"]}" stroke-opacity="{p["inner_hi_op"] * 1.4:.2f}" stroke-width="1"/>'
            f'<circle cx="{kx + 14}" cy="200" r="3" fill="{dot_col}"/>'
            f'<text x="{kx + 24}" y="205" font-family="{FONT_SANS}" font-size="16" font-weight="800" fill="{p["text"]}">{esc(val)}</text>'
            f'<text x="{kx + 14}" y="220" font-family="{FONT_MONO}" font-size="8.6" font-weight="600" letter-spacing="0.8" fill="{p["muted"]}">{esc(lbl)}</text>'
            f'</g>'
        )
        kx += kw + 10

    defs = f"""{card_defs_common(p, "h")}
  <linearGradient id="hNameGrad" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{p['name_a']}"/>
    <stop offset="100%" stop-color="{p['name_b']}"/>
  </linearGradient>
  <radialGradient id="hGlow1" cx="0.84" cy="0.22" r="0.52">
    <stop offset="0%" stop-color="{p['glow_1']}" stop-opacity="{p['glow_op'] * 1.2:.2f}"/>
    <stop offset="100%" stop-color="{p['glow_1']}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="hGlow2" cx="0.62" cy="0.92" r="0.48">
    <stop offset="0%" stop-color="{p['glow_2']}" stop-opacity="{p['glow_op']:.2f}"/>
    <stop offset="100%" stop-color="{p['glow_2']}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="hGlow3" cx="0.14" cy="0.08" r="0.38">
    <stop offset="0%" stop-color="{p['glow_3']}" stop-opacity="{p['glow_op'] * 0.65:.2f}"/>
    <stop offset="100%" stop-color="{p['glow_3']}" stop-opacity="0"/>
  </radialGradient>
  <clipPath id="hClip">
    <rect x="8" y="8" width="884" height="240" rx="20"/>
  </clipPath>"""

    css = """
  .hdot {
    transform-box: fill-box;
    transform-origin: center;
    animation: hWave 4.8s ease-in-out infinite;
  }
  .aura { animation: auraDrift 9s ease-in-out infinite; }
  .aura2 { animation: auraDrift 11s ease-in-out infinite reverse; }
  .ping {
    transform-box: fill-box;
    transform-origin: center;
    animation: pingRing 2.4s cubic-bezier(0,0,0.2,1) infinite;
  }
  @keyframes hWave {
    0%, 100% { transform: scale(1); }
    50% { transform: scale(0.72); }
  }
  @keyframes auraDrift {
    0%, 100% { transform: translate(0px, 0px); }
    50% { transform: translate(-18px, 10px); }
  }
  @keyframes pingRing {
    0% { transform: scale(1); opacity: 0.75; }
    85%, 100% { transform: scale(2.8); opacity: 0; }
  }"""

    body = f"""
  <g filter="url(#hSh)">
    <rect x="8" y="8" width="884" height="240" rx="20" fill="url(#hCardBg)"/>
  </g>
  <g clip-path="url(#hClip)">
    {"".join(grid_lines)}
    <ellipse class="aura" cx="760" cy="48" rx="340" ry="180" fill="url(#hGlow1)"/>
    <ellipse class="aura2" cx="560" cy="230" rx="300" ry="150" fill="url(#hGlow2)"/>
    <ellipse cx="140" cy="20" rx="240" ry="120" fill="url(#hGlow3)"/>
    {"".join(dots)}
    <!-- Crisp top accent ribbon -->
    <rect x="8" y="8" width="884" height="3" fill="url(#hAccent)" fill-opacity="0.85"/>
  </g>
  <!-- Double-bevel specular rim -->
  <rect x="8.5" y="8.5" width="883" height="239" rx="19.5" fill="none" stroke="url(#hRim)" stroke-width="1"/>
  <rect x="10" y="10" width="880" height="236" rx="18" fill="none" stroke="{p['inner_hi']}" stroke-opacity="{p['inner_hi_op']:.2f}" stroke-width="1"/>

  <!-- Status Badge -->
  <g>
    <rect x="42" y="34" width="222" height="26" rx="13" fill="{p['surface_2']}" fill-opacity="0.9" stroke="{p['chip_bd']}" stroke-width="1"/>
    <circle class="ping" cx="57" cy="47" r="3.5" fill="#22c55e"/>
    <circle cx="57" cy="47" r="3.5" fill="#22c55e"/>
    <text x="68" y="51" font-family="{FONT_MONO}" font-size="10.2" font-weight="600" letter-spacing="0.4" fill="{p['text_2']}">@{esc(USERNAME)}  &#x00B7;  {esc(location)}</text>
  </g>

  <!-- Hero Title -->
  <text x="42" y="120" font-family="{FONT_SANS}" font-size="52" font-weight="800" letter-spacing="-2.1" fill="url(#hNameGrad)">{esc(name)}</text>
  <text x="44" y="152" font-family="{FONT_SANS}" font-size="17" font-weight="500" fill="{p['muted']}">{esc(HERO_ROLE)}</text>

  <!-- KPI Glass Chips -->
  {"".join(kpi_svg)}
"""
    return svg_wrap(900, 260, f"{name} — @{USERNAME}", css, defs, body)


def render_bar(user: dict[str, Any], mode: str) -> str:
    p = palette(mode)
    pub_repos = max(0, int(user.get("public_repos", 0)) - 1)
    chips = [("Kotlin", "#7F52FF"), ("TypeScript", "#3178C6"), ("Android", "#22c55e"), ("Edge", "#f97316")]
    chip_svg = []
    cx = 526
    for lbl, col in chips:
        cw = len(lbl) * 6.8 + 26
        chip_svg.append(
            f'<rect x="{cx:.1f}" y="26" width="{cw:.1f}" height="24" rx="12" fill="{p["chip_bg"]}" stroke="{p["chip_bd"]}" stroke-width="1"/>'
            f'<circle cx="{cx + 11:.1f}" cy="38" r="3.2" fill="{col}"/>'
            f'<text x="{cx + 20:.1f}" y="41.5" font-family="{FONT_SANS}" font-size="10.5" font-weight="600" fill="{p["chip_txt"]}">{esc(lbl)}</text>'
        )
        cx += cw + 6

    defs = f"""{card_defs_common(p, "b")}"""
    body = f"""
  <g filter="url(#bSh)">
    <rect x="8" y="6" width="884" height="64" rx="16" fill="url(#bCardBg)"/>
  </g>
  <rect x="8.5" y="6.5" width="883" height="63" rx="15.5" fill="none" stroke="url(#bRim)" stroke-width="1"/>
  <rect x="24" y="18" width="40" height="40" rx="12" fill="{p['surface_2']}" stroke="{p['chip_bd']}" stroke-width="1"/>
  <g transform="translate(33, 27) scale(1.375)">
    <path d="{OCTOCAT_PATH}" fill="{p['gh_fill']}"/>
  </g>
  <text x="78" y="34" font-family="{FONT_SANS}" font-size="15.5" font-weight="800" fill="{p['text']}">github.com/{esc(USERNAME)}</text>
  <text x="78" y="52" font-family="{FONT_SANS}" font-size="12" font-weight="500" fill="{p['muted']}">Explore all {pub_repos} public repositories  &#x00B7;  Live synced via GitHub API</text>
  {"".join(chip_svg)}
  <rect x="840" y="21" width="34" height="34" rx="10" fill="{p['surface_2']}" stroke="{p['chip_bd']}" stroke-width="1"/>
  <text x="857" y="43" text-anchor="middle" font-family="{FONT_SANS}" font-size="15" font-weight="600" fill="{p['text_2']}">&#x2197;</text>
"""
    return svg_wrap(900, 78, f"github.com/{USERNAME} — {pub_repos} repositories", "", defs, body)


def render_title(index: str, eyebrow: str, title: str, mode: str) -> str:
    p = palette(mode)
    defs = f"""
  <linearGradient id="tAcc" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{p['accent_grad_a']}"/>
    <stop offset="50%" stop-color="{p['accent_grad_b']}"/>
    <stop offset="100%" stop-color="{p['accent_grad_c']}"/>
  </linearGradient>
  <linearGradient id="tLine" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{p['chip_bd']}" stop-opacity="1"/>
    <stop offset="100%" stop-color="{p['chip_bd']}" stop-opacity="0"/>
  </linearGradient>"""
    body = f"""
  <rect x="12" y="22" width="4" height="30" rx="2" fill="url(#tAcc)"/>
  <text x="26" y="30" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="1.6" fill="{p['eyebrow']}">{esc(index)} // {esc(eyebrow)}</text>
  <text x="26" y="53" font-family="{FONT_SANS}" font-size="23" font-weight="800" letter-spacing="-0.6" fill="{p['text']}">{esc(title)}</text>
  <line x1="280" y1="45" x2="888" y2="45" stroke="url(#tLine)" stroke-width="1"/>
"""
    return svg_wrap(900, 64, title, "", defs, body)


def render_feature(repo: dict[str, Any], mode: str) -> str:
    p = palette(mode)
    name = repo["name"]
    desc = repo_desc(repo)
    stars = repo.get("stargazers_count", 0)
    langs_dict = repo.get("languages") or {}
    langs = list(langs_dict.keys())[:4] or ([repo["language"]] if repo.get("language") else [])
    hl_lines = wrap_text(desc, 26, 3)
    footer_lines = wrap_text(desc, 108, 1)
    star_lbl = "1 star" if stars == 1 else f"{stars} stars"

    # Build pill badges for front glass sheet
    pills = []
    px, py = 326, 114
    for lang in langs:
        pw = max(62, len(lang) * 7.6 + 26)
        if px + pw > 520:
            px = 326
            py += 29
        pills.append(
            f'<rect x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="22" rx="11" fill="#f3f0e8" stroke="#e2dcd0" stroke-width="1"/>'
            f'<circle cx="{px + 11:.1f}" cy="{py + 11:.1f}" r="3.4" fill="{lang_color(lang)}"/>'
            f'<text x="{px + 20:.1f}" y="{py + 14.8:.1f}" font-family="{FONT_SANS}" font-size="10.8" font-weight="700" fill="#1c1917">{esc(lang)}</text>'
        )
        px += pw + 6

    # Animated equalizer bars inside the back obsidian audio player window
    eq_bars = []
    eq_h = [16, 28, 22, 38, 26, 44, 34, 24, 40, 30, 18, 32, 24, 14]
    for i, bh in enumerate(eq_h):
        bx = 594 + i * 11
        by = 148 - bh
        delay = -round((i * 0.14) % 1.6, 2)
        eq_bars.append(
            f'<rect class="feq" x="{bx}" y="{by}" width="6.5" height="{bh}" rx="3.2" '
            f'fill="url(#feqGrad)" style="animation-delay:{delay}s"/>'
        )

    # Subtle radial acoustic rings behind the showcase
    rings = "".join(
        f'<circle cx="450" cy="156" r="{r}" fill="none" stroke="#ffffff" stroke-opacity="{op}" stroke-width="1"/>'
        for r, op in ((190, 0.08), (275, 0.06), (360, 0.04), (445, 0.03))
    )

    hl_svg = "".join(
        f'<text x="58" y="{126 + idx * 21}" font-family="{FONT_SANS}" font-size="15" font-weight="800" letter-spacing="-0.3" fill="#181615">{esc(line)}</text>'
        for idx, line in enumerate(hl_lines)
    )
    rules = "".join(
        f'<line x1="58" y1="{y}" x2="294" y2="{y}" stroke="#e7dfd0" stroke-width="1"/>'
        for y in (194, 214, 234)
    )

    defs = f"""{card_defs_common(p, "f")}
  <linearGradient id="featStage" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#ff6b35"/>
    <stop offset="48%" stop-color="#f03e2f"/>
    <stop offset="100%" stop-color="#a21caf"/>
  </linearGradient>
  <radialGradient id="featSpot1" cx="0.22" cy="0.18" r="0.58">
    <stop offset="0%" stop-color="#fde047" stop-opacity="0.34"/>
    <stop offset="100%" stop-color="#fde047" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="featSpot2" cx="0.88" cy="0.82" r="0.5">
    <stop offset="0%" stop-color="#f43f5e" stop-opacity="0.45"/>
    <stop offset="100%" stop-color="#f43f5e" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="feqGrad" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#fde047"/>
    <stop offset="55%" stop-color="#fb923c"/>
    <stop offset="100%" stop-color="#f43f5e"/>
  </linearGradient>
  <linearGradient id="progGrad" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="#fb923c"/>
    <stop offset="100%" stop-color="#ec4899"/>
  </linearGradient>
  <clipPath id="featClip">
    <path d="{top_rounded_path(8, 8, 884, 294, 20)}"/>
  </clipPath>
  <filter id="backWinSh" x="-15%" y="-20%" width="130%" height="150%">
    <feDropShadow dx="0" dy="20" stdDeviation="18" flood-color="#2e0428" flood-opacity="0.52"/>
  </filter>
  <filter id="frontCardSh" x="-15%" y="-20%" width="130%" height="150%">
    <feDropShadow dx="0" dy="18" stdDeviation="16" flood-color="#450a0a" flood-opacity="0.38"/>
  </filter>"""

    css = """
  .f-front {
    transform-box: fill-box;
    transform-origin: center;
    animation: floatFront 6.8s ease-in-out infinite;
  }
  .f-back {
    transform-box: fill-box;
    transform-origin: center;
    animation: floatBack 7.6s ease-in-out infinite;
  }
  .feq {
    transform-box: fill-box;
    transform-origin: bottom center;
    animation: feqBeat 1.5s ease-in-out infinite;
  }
  .scrub { animation: scrubMove 9s ease-in-out infinite; }
  @keyframes floatFront {
    0%, 100% { transform: rotate(-1.8deg) translateY(0px); }
    50% { transform: rotate(-0.8deg) translateY(-5px); }
  }
  @keyframes floatBack {
    0%, 100% { transform: rotate(2.1deg) translateY(0px); }
    50% { transform: rotate(1.1deg) translateY(4px); }
  }
  @keyframes feqBeat {
    0%, 100% { transform: scaleY(0.42); }
    50% { transform: scaleY(1); }
  }
  @keyframes scrubMove {
    0%, 100% { transform: translateX(0px); }
    50% { transform: translateX(74px); }
  }"""

    body = f"""
  <g filter="url(#fSh)">
    <rect x="8" y="8" width="884" height="378" rx="20" fill="url(#fCardBg)"/>
  </g>
  <g clip-path="url(#featClip)">
    <rect x="8" y="8" width="884" height="294" fill="url(#featStage)"/>
    <rect x="8" y="8" width="884" height="294" fill="url(#featSpot1)"/>
    <rect x="8" y="8" width="884" height="294" fill="url(#featSpot2)"/>
    {rings}
    <!-- Top corner editorial badge -->
    <rect x="34" y="28" width="136" height="24" rx="12" fill="#000000" fill-opacity="0.24" stroke="#ffffff" stroke-opacity="0.28" stroke-width="1"/>
    <circle cx="48" cy="40" r="3" fill="#fde047"/>
    <text x="58" y="43.5" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="1" fill="#ffffff">FLAGSHIP BUILD</text>

    <!-- Back Plane: Dark Obsidian Audio Player Window -->
    <g class="f-back" filter="url(#backWinSh)">
      <rect x="526" y="34" width="326" height="226" rx="16" fill="#0f111a" fill-opacity="0.96" stroke="#ffffff" stroke-opacity="0.2" stroke-width="1"/>
      <circle cx="546" cy="52" r="4" fill="#fb7185"/>
      <circle cx="560" cy="52" r="4" fill="#fbbf24"/>
      <circle cx="574" cy="52" r="4" fill="#4ade80"/>
      <text x="834" y="55" text-anchor="end" font-family="{FONT_MONO}" font-size="9" font-weight="600" fill="#94a3b8">320 KBPS &#x00B7; LOSSLESS</text>
      <line x1="544" y1="66" x2="834" y2="66" stroke="#ffffff" stroke-opacity="0.08" stroke-width="1"/>
      <!-- Live EQ Deck -->
      <rect x="578" y="86" width="186" height="74" rx="10" fill="#181b29" stroke="#ffffff" stroke-opacity="0.07" stroke-width="1"/>
      {"".join(eq_bars)}
      <!-- Now Playing Metadata -->
      <rect x="578" y="176" width="132" height="7" rx="3.5" fill="#f8fafc" fill-opacity="0.88"/>
      <rect x="578" y="191" width="88" height="5.5" rx="2.7" fill="#94a3b8" fill-opacity="0.65"/>
      <!-- Animated Progress Track -->
      <rect x="578" y="216" width="186" height="4" rx="2" fill="#334155"/>
      <rect x="578" y="216" width="98" height="4" rx="2" fill="url(#progGrad)"/>
      <circle class="scrub" cx="634" cy="218" r="5" fill="#fde047"/>
      <text x="578" y="238" font-family="{FONT_MONO}" font-size="8.8" fill="#94a3b8">10-BAND EQ</text>
      <text x="764" y="238" text-anchor="end" font-family="{FONT_MONO}" font-size="8.8" fill="#fde047">SYNCED LYRICS</text>
    </g>

    <!-- Front Plane: Tilted Ivory Spec Sheet -->
    <g class="f-front" filter="url(#frontCardSh)">
      <rect x="34" y="72" width="510" height="192" rx="16" fill="#fcfbf7" stroke="#ffffff" stroke-width="1.5"/>
      <line x1="308" y1="94" x2="308" y2="242" stroke="#e7dfd0" stroke-width="1"/>
      <text x="58" y="100" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="1.2" fill="#e11d48">FEATURED ARCHITECTURE</text>
      {hl_svg}
      {rules}
      <text x="326" y="100" font-family="{FONT_MONO}" font-size="9.2" font-weight="700" letter-spacing="0.9" fill="#78716c">BUILT WITH</text>
      {"".join(pills)}
      <rect x="326" y="204" width="128" height="32" rx="9" fill="#181615"/>
      <text x="390" y="224" text-anchor="middle" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="#ffffff">View on GitHub</text>
      {star_icon(466, 213, 13, "#d97706")}
      <text x="484" y="224" font-family="{FONT_SANS}" font-size="12" font-weight="800" fill="#1c1917">{esc(star_lbl)}</text>
    </g>
  </g>

  <!-- Crisp Footer Deck -->
  <line x1="8" y1="302" x2="892" y2="302" stroke="{p['hairline']}" stroke-width="1"/>
  {lang_badge_svg(repo.get("language"), 28, 322, 42, mode)}
  <text x="84" y="339" font-family="{FONT_SANS}" font-size="18.5" font-weight="800" letter-spacing="-0.4" fill="{p['text']}">{esc(name)}</text>
  {lang_mini_bar(langs_dict, 204, 330, 128, 6, mode, "fLangBar")}
  <text x="84" y="361" font-family="{FONT_SANS}" font-size="12.5" font-weight="400" fill="{p['muted']}">{esc(footer_lines[0] if footer_lines else repo['full_name'])}</text>
  <!-- Right pill CTA -->
  <rect x="748" y="325" width="124" height="36" rx="10" fill="{p['surface_2']}" stroke="{p['chip_bd']}" stroke-width="1"/>
  <text x="810" y="348" text-anchor="middle" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="{p['text']}">Open Repo  &#x2197;</text>
  <!-- Outer double-bevel rim -->
  <rect x="8.5" y="8.5" width="883" height="377" rx="19.5" fill="none" stroke="url(#fRim)" stroke-width="1"/>
"""
    return svg_wrap(900, 396, f"{name}: {desc}", css, defs, body)


# ─── 4 BESPOKE 3D / GLASS PROJECT SCENES ───────────────────────────────────────
def scene_waveform(repo: dict[str, Any], cx: int, cw: int) -> tuple[str, str, str]:
    """Cosmic indigo-violet daemon studio with mirrored lime-to-cyan waveform & reflection."""
    defs = f"""
  <linearGradient id="wfBg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#0f0a29"/>
    <stop offset="52%" stop-color="#1e1554"/>
    <stop offset="100%" stop-color="#3b1d87"/>
  </linearGradient>
  <radialGradient id="wfGlow" cx="0.72" cy="0.22" r="0.6">
    <stop offset="0%" stop-color="#a855f7" stop-opacity="0.48"/>
    <stop offset="100%" stop-color="#a855f7" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="wfBar" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#e9ff47"/>
    <stop offset="55%" stop-color="#a3e635"/>
    <stop offset="100%" stop-color="#22d3ee"/>
  </linearGradient>
  <linearGradient id="wfRef" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#22d3ee" stop-opacity="0.32"/>
    <stop offset="100%" stop-color="#22d3ee" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="scClip"><path d="{top_rounded_path(cx, 8, cw, 206, 18)}"/></clipPath>"""

    css = """
  .wfb {
    transform-box: fill-box;
    transform-origin: bottom center;
    animation: wfPulse 1.65s ease-in-out infinite;
  }
  .wdot { animation: wBlink 2s ease-in-out infinite; }
  @keyframes wfPulse {
    0%, 100% { transform: scaleY(0.42); opacity: 0.85; }
    50% { transform: scaleY(1); opacity: 1; }
  }
  @keyframes wBlink {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.35; }
  }"""

    heights = [16, 26, 40, 28, 56, 44, 72, 54, 86, 62, 46, 78, 92, 64, 38, 60, 82, 52, 34, 58, 42, 26, 48, 30, 18]
    bars = []
    start_x = cx + 28
    step = (cw - 56) / len(heights)
    base_y = 176
    for i, bh in enumerate(heights):
        bx = start_x + i * step
        delay = -round((i * 0.12) % 1.65, 2)
        dur = round(1.25 + (i % 5) * 0.16, 2)
        bars.append(
            f'<rect class="wfb" x="{bx:.1f}" y="{base_y - bh:.1f}" width="6.8" height="{bh}" rx="3.4" '
            f'fill="url(#wfBar)" style="animation-delay:{delay}s;animation-duration:{dur}s"/>'
            f'<rect x="{bx:.1f}" y="{base_y + 3}" width="6.8" height="{bh * 0.34:.1f}" rx="2" fill="url(#wfRef)"/>'
        )

    body = f"""
  <g clip-path="url(#scClip)">
    <rect x="{cx}" y="8" width="{cw}" height="206" fill="url(#wfBg)"/>
    <rect x="{cx}" y="8" width="{cw}" height="206" fill="url(#wfGlow)"/>
    <!-- Perspective grid floor -->
    <line x1="{cx}" y1="{base_y + 1}" x2="{cx + cw}" y2="{base_y + 1}" stroke="#a3e635" stroke-opacity="0.28" stroke-width="1"/>
    <!-- Top HUD Glass Bar -->
    <rect x="{cx + 18}" y="24" width="{cw - 36}" height="38" rx="11" fill="#0b0720" fill-opacity="0.58" stroke="#c4b5fd" stroke-opacity="0.25" stroke-width="1"/>
    <text x="{cx + 34}" y="47" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="#f8fafc">{esc(repo['full_name'])}</text>
    <rect x="{cx + cw - 110}" y="33" width="78" height="20" rx="10" fill="#1e293b" fill-opacity="0.7" stroke="#a3e635" stroke-opacity="0.5" stroke-width="1"/>
    <circle class="wdot" cx="{cx + cw - 98}" cy="43" r="3" fill="#bef264"/>
    <text x="{cx + cw - 90}" y="46.5" font-family="{FONT_MONO}" font-size="8.6" font-weight="700" fill="#e9ff47">ART 24/7</text>
    {"".join(bars)}
  </g>"""
    return defs, css, body


def scene_pills(repo: dict[str, Any], cx: int, cw: int) -> tuple[str, str, str]:
    """Molten amber-gold stage with topographic contours & fanned frosted stat cards."""
    stars = repo.get("stargazers_count", 0)
    star_word = "star" if stars == 1 else "stars"
    pushed = format_push_date(repo.get("pushed_at", ""))
    lang = repo.get("language") or "Code"
    lbg, lcode, dark_txt = LANG_META.get(lang, ("#334155", lang[:2].upper(), False))
    lfg = "#0f172a" if dark_txt else "#ffffff"
    share_sub = primary_lang_share(repo)

    defs = f"""
  <linearGradient id="gdBg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#fde047"/>
    <stop offset="50%" stop-color="#f59e0b"/>
    <stop offset="100%" stop-color="#b45309"/>
  </linearGradient>
  <radialGradient id="gdSpot" cx="0.24" cy="0.2" r="0.65">
    <stop offset="0%" stop-color="#fef9c3" stop-opacity="0.6"/>
    <stop offset="100%" stop-color="#fef9c3" stop-opacity="0"/>
  </radialGradient>
  <clipPath id="scClip"><path d="{top_rounded_path(cx, 8, cw, 206, 18)}"/></clipPath>
  <filter id="plSh" x="-15%" y="-25%" width="130%" height="165%">
    <feDropShadow dx="0" dy="10" stdDeviation="10" flood-color="#451a03" flood-opacity="0.28"/>
  </filter>"""

    css = """
  .pl1, .pl2, .pl3 { animation: plFloat 5s ease-in-out infinite; }
  .pl2 { animation-delay: -1.6s; }
  .pl3 { animation-delay: -3.2s; }
  @keyframes plFloat {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-4.5px); }
  }"""

    # Topographic concentric contour arcs
    arcs = "".join(
        f'<circle cx="{cx + cw - 30}" cy="180" r="{r}" fill="none" stroke="#fffbeb" stroke-opacity="{op}" stroke-width="1.2"/>'
        for r, op in ((90, 0.25), (150, 0.18), (215, 0.13), (285, 0.09))
    )

    px = cx + (cw - 278) / 2
    body = f"""
  <g clip-path="url(#scClip)">
    <rect x="{cx}" y="8" width="{cw}" height="206" fill="url(#gdBg)"/>
    <rect x="{cx}" y="8" width="{cw}" height="206" fill="url(#gdSpot)"/>
    {arcs}
    <!-- Fanned Frosted Glass Deck -->
    <g class="pl1" filter="url(#plSh)">
      <rect x="{px - 16:.1f}" y="28" width="276" height="46" rx="14" fill="#fffdf7" stroke="#ffffff" stroke-width="1.2"/>
      <rect x="{px - 4:.1f}" y="38" width="26" height="26" rx="8" fill="#fef3c7"/>
      {star_icon(px + 2.5, 44.5, 13, "#d97706")}
      <text x="{px + 32:.1f}" y="49" font-family="{FONT_SANS}" font-size="13.8" font-weight="800" fill="#18181b">{stars} {star_word}</text>
      <text x="{px + 32:.1f}" y="64" font-family="{FONT_SANS}" font-size="10.5" font-weight="500" fill="#71717a">verified on GitHub</text>
      <text x="{px + 244:.1f}" y="55" text-anchor="end" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="#b45309">LIVE</text>
    </g>

    <g class="pl2" filter="url(#plSh)">
      <rect x="{px + 18:.1f}" y="87" width="276" height="46" rx="14" fill="#fffdf7" stroke="#ffffff" stroke-width="1.2"/>
      <rect x="{px + 30:.1f}" y="97" width="26" height="26" rx="8" fill="#dcfce7"/>
      <text x="{px + 43:.1f}" y="115" text-anchor="middle" font-family="{FONT_SANS}" font-size="14" font-weight="800" fill="#15803d">&#x2191;</text>
      <text x="{px + 66:.1f}" y="108" font-family="{FONT_SANS}" font-size="13.8" font-weight="800" fill="#18181b">Last push</text>
      <text x="{px + 66:.1f}" y="123" font-family="{FONT_SANS}" font-size="10.5" font-weight="500" fill="#71717a">{esc(pushed)}</text>
      <circle cx="{px + 276:.1f}" cy="110" r="4" fill="#22c55e"/>
    </g>

    <g class="pl3" filter="url(#plSh)">
      <rect x="{px - 8:.1f}" y="146" width="276" height="46" rx="14" fill="#fffdf7" stroke="#ffffff" stroke-width="1.2"/>
      <rect x="{px + 4:.1f}" y="156" width="26" height="26" rx="8" fill="{lbg}"/>
      <text x="{px + 17:.1f}" y="173" text-anchor="middle" font-family="{FONT_SANS}" font-size="10" font-weight="800" fill="{lfg}">{esc(lcode)}</text>
      <text x="{px + 40:.1f}" y="167" font-family="{FONT_SANS}" font-size="13.8" font-weight="800" fill="#18181b">{esc(lang)}</text>
      <text x="{px + 40:.1f}" y="182" font-family="{FONT_SANS}" font-size="10.5" font-weight="500" fill="#71717a">{esc(share_sub)}</text>
    </g>
  </g>"""
    return defs, css, body


def scene_matrix(repo: dict[str, Any], cx: int, cw: int) -> tuple[str, str, str]:
    """Deep obsidian blueprint matrix with glowing LED dots, laser scanline & glass clone bar."""
    word = repo["name"].upper()[:8]
    pixel_w = sum(len(FONT_5X7.get(ch, FONT_5X7[" "])[0]) for ch in word) + max(0, len(word) - 1)
    total_cols = max(pixel_w + 4, 51)
    total_rows = 11
    step_x = (cw - 38) / total_cols
    step_y = 9.8
    ox = cx + 19
    oy = 36
    start_c = (total_cols - pixel_w) // 2
    start_r = 2

    lit: set[tuple[int, int]] = set()
    cc = start_c
    for ch in word:
        glyph = FONT_5X7.get(ch, FONT_5X7[" "])
        gw = len(glyph[0])
        for rr in range(7):
            for xx in range(gw):
                if glyph[rr][xx] == "1":
                    lit.add((cc + xx, start_r + rr))
        cc += gw + 1

    dim_dots = []
    glow_dots = []
    core_dots = []
    for r in range(total_rows):
        for c in range(total_cols):
            dx = ox + c * step_x + step_x / 2
            dy = oy + r * step_y + step_y / 2
            if (c, r) in lit:
                glow_dots.append(f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="3.4" fill="#38bdf8"/>')
                core_dots.append(f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="2.55" fill="#f8fafc"/>')
            else:
                dim_dots.append(f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="1.4" fill="#1e293b"/>')

    defs = f"""
  <linearGradient id="mxBg" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#05080f"/>
    <stop offset="60%" stop-color="#0a1220"/>
    <stop offset="100%" stop-color="#0d1729"/>
  </linearGradient>
  <radialGradient id="mxGlow" cx="0.5" cy="0.45" r="0.55">
    <stop offset="0%" stop-color="#0ea5e9" stop-opacity="0.22"/>
    <stop offset="100%" stop-color="#0ea5e9" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="scanL" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="#22d3ee" stop-opacity="0"/>
    <stop offset="50%" stop-color="#22d3ee" stop-opacity="0.32"/>
    <stop offset="100%" stop-color="#22d3ee" stop-opacity="0"/>
  </linearGradient>
  <filter id="ledGlow" x="-15%" y="-25%" width="130%" height="150%">
    <feGaussianBlur stdDeviation="2.6"/>
  </filter>
  <clipPath id="scClip"><path d="{top_rounded_path(cx, 8, cw, 206, 18)}"/></clipPath>"""

    css = """
  .mx-scan { animation: mxSweep 4.4s linear infinite; }
  @keyframes mxSweep {
    0% { transform: translateX(-120px); }
    100% { transform: translateX(460px); }
  }"""

    clone_cmd = f"gh repo clone {repo['full_name']}"
    body = f"""
  <g clip-path="url(#scClip)">
    <rect x="{cx}" y="8" width="{cw}" height="206" fill="url(#mxBg)"/>
    <rect x="{cx}" y="8" width="{cw}" height="206" fill="url(#mxGlow)"/>
    <!-- Corner blueprint registration marks -->
    <path d="M {cx + 16} 26 v -8 h 8 M {cx + cw - 24} 18 h 8 v 8" fill="none" stroke="#38bdf8" stroke-opacity="0.45" stroke-width="1.2"/>
    <text x="{cx + 30}" y="27" font-family="{FONT_MONO}" font-size="8.8" font-weight="700" letter-spacing="1" fill="#38bdf8">EDGE  &#x00B7;  KV</text>
    <text x="{cx + cw - 30}" y="27" text-anchor="end" font-family="{FONT_MONO}" font-size="8.8" fill="#64748b">MATRIX // 03</text>
    {"".join(dim_dots)}
    <g filter="url(#ledGlow)" opacity="0.65">{"".join(glow_dots)}</g>
    {"".join(core_dots)}
    <rect class="mx-scan" x="{cx}" y="28" width="96" height="122" fill="url(#scanL)"/>
    <!-- Glossy Clone Bar -->
    <rect x="{cx + 18}" y="160" width="{cw - 36}" height="38" rx="10" fill="#0b1120" fill-opacity="0.95" stroke="#334155" stroke-width="1"/>
    <text x="{cx + 32}" y="183" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="#38bdf8">&#x276F;</text>
    <text x="{cx + 46}" y="183" font-family="{FONT_MONO}" font-size="10.8" font-weight="500" fill="#e2e8f0">{esc(clone_cmd)}</text>
    <rect x="{cx + cw - 78}" y="167" width="52" height="24" rx="7" fill="#f8fafc"/>
    <text x="{cx + cw - 52}" y="182.5" text-anchor="middle" font-family="{FONT_SANS}" font-size="10.5" font-weight="800" fill="#0f172a">Clone</text>
  </g>"""
    return defs, css, body


def scene_mindmap(repo: dict[str, Any], cx: int, cw: int) -> tuple[str, str, str]:
    """Emerald glass neural mindmap with curved Bézier energy paths & glowing topic nodes."""
    hub_x = cx + cw / 2
    hub_y = 112.0
    raw_items: list[str] = []
    for k in list((repo.get("languages") or {}).keys())[:4]:
        raw_items.append(k)
    for t in (repo.get("topics") or []):
        if t.lower() not in [x.lower() for x in raw_items]:
            raw_items.append(t)
        if len(raw_items) >= 8:
            break

    slots = [
        (-136, -58, "#3178C6", "#ffffff"),
        (-152, 6,   "#fef3c7", "#1e293b"),
        (-124, 68,  "#064e3b", "#bbf7d0"),
        (0,    -68, "#d1fae5", "#064e3b"),
        (126,  -56, "#e0f2fe", "#0c4a6e"),
        (148,  8,   "#dcfce7", "#14532d"),
        (120,  68,  "#0f172a", "#f8fafc"),
        (0,    70,  "#fef9c3", "#1c1917"),
    ]

    paths_svg = []
    nodes_svg = []
    for idx, label in enumerate(raw_items[:8]):
        dx, dy, bg, fg = slots[idx]
        nx, ny = hub_x + dx, hub_y + dy
        mx, my = hub_x + dx * 0.5, hub_y + dy * 0.12
        pw = max(56, len(label) * 6.8 + 22)
        paths_svg.append(
            f'<path d="M {hub_x:.1f} {hub_y:.1f} Q {mx:.1f} {my:.1f} {nx:.1f} {ny:.1f}" '
            f'fill="none" stroke="#a7f3d0" stroke-opacity="0.58" stroke-width="1.5" stroke-dasharray="3.5 3.5"/>'
        )
        delay = -round(idx * 0.6, 2)
        nodes_svg.append(
            f'<g class="nd" filter="url(#ndSh)" style="animation-delay:{delay}s">'
            f'<rect x="{nx - pw / 2:.1f}" y="{ny - 12.5:.1f}" width="{pw:.1f}" height="25" rx="12.5" fill="{bg}" stroke="#ffffff" stroke-opacity="0.55" stroke-width="1"/>'
            f'<text x="{nx:.1f}" y="{ny + 4:.1f}" text-anchor="middle" font-family="{FONT_SANS}" font-size="10.5" font-weight="800" fill="{fg}">{esc(label)}</text></g>'
        )

    defs = f"""
  <linearGradient id="mmBg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#059669"/>
    <stop offset="52%" stop-color="#047857"/>
    <stop offset="100%" stop-color="#064e3b"/>
  </linearGradient>
  <radialGradient id="mmGlow" cx="0.5" cy="0.5" r="0.55">
    <stop offset="0%" stop-color="#6ee7b7" stop-opacity="0.34"/>
    <stop offset="100%" stop-color="#6ee7b7" stop-opacity="0"/>
  </radialGradient>
  <clipPath id="scClip"><path d="{top_rounded_path(cx, 8, cw, 206, 18)}"/></clipPath>
  <filter id="ndSh" x="-20%" y="-35%" width="140%" height="180%">
    <feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#022c22" flood-opacity="0.35"/>
  </filter>
  <filter id="hubGlow" x="-25%" y="-40%" width="150%" height="190%">
    <feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="#022c22" flood-opacity="0.52"/>
  </filter>"""

    css = """
  .nd { animation: ndFloat 5.6s ease-in-out infinite; }
  .orb-r {
    transform-box: fill-box;
    transform-origin: center;
    animation: orbSpin 26s linear infinite;
  }
  @keyframes ndFloat {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-3.8px); }
  }
  @keyframes orbSpin {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
  }"""

    hub_w = max(92, len(repo["name"]) * 11.5 + 38)
    body = f"""
  <g clip-path="url(#scClip)">
    <rect x="{cx}" y="8" width="{cw}" height="206" fill="url(#mmBg)"/>
    <rect x="{cx}" y="8" width="{cw}" height="206" fill="url(#mmGlow)"/>
    <circle class="orb-r" cx="{hub_x:.1f}" cy="{hub_y:.1f}" r="66" fill="none" stroke="#a7f3d0" stroke-opacity="0.22" stroke-width="1" stroke-dasharray="4 6"/>
    <circle cx="{hub_x:.1f}" cy="{hub_y:.1f}" r="118" fill="none" stroke="#a7f3d0" stroke-opacity="0.14" stroke-width="1"/>
    {"".join(paths_svg)}
    {"".join(nodes_svg)}
    <g filter="url(#hubGlow)">
      <rect x="{hub_x - hub_w / 2:.1f}" y="{hub_y - 21:.1f}" width="{hub_w:.1f}" height="42" rx="21" fill="#ffffff"/>
      <rect x="{hub_x - hub_w / 2 + 2:.1f}" y="{hub_y - 19:.1f}" width="{hub_w - 4:.1f}" height="38" rx="19" fill="none" stroke="#a7f3d0" stroke-width="1.2"/>
      <text x="{hub_x:.1f}" y="{hub_y + 6:.1f}" text-anchor="middle" font-family="{FONT_SANS}" font-size="16.5" font-weight="800" fill="#064e3b">{esc(repo['name'])}</text>
    </g>
  </g>"""
    return defs, css, body


def render_grid_card(repo: dict[str, Any], side: str, scene: str, mode: str) -> str:
    p = palette(mode)
    cx = 8 if side == "left" else 7
    cw = 435
    uid = f"g{repo['name'].replace('-', '')}"

    if scene == "waveform":
        s_defs, css, scene_body = scene_waveform(repo, cx, cw)
    elif scene == "pills":
        s_defs, css, scene_body = scene_pills(repo, cx, cw)
    elif scene == "matrix":
        s_defs, css, scene_body = scene_matrix(repo, cx, cw)
    else:
        s_defs, css, scene_body = scene_mindmap(repo, cx, cw)

    defs = card_defs_common(p, uid) + s_defs
    desc_lines = wrap_text(repo_desc(repo), 53, 2)
    desc_svg = "".join(
        f'<text x="{cx + 60}" y="{255 + i * 16}" font-family="{FONT_SANS}" font-size="11.6" font-weight="400" fill="{p["muted"]}">{esc(line)}</text>'
        for i, line in enumerate(desc_lines)
    )

    body = f"""
  <g filter="url(#{uid}Sh)">
    <rect x="{cx}" y="8" width="{cw}" height="292" rx="18" fill="url(#{uid}CardBg)"/>
  </g>
  {scene_body}
  <line x1="{cx}" y1="214" x2="{cx + cw}" y2="214" stroke="{p['hairline']}" stroke-width="1"/>
  {lang_badge_svg(repo.get("language"), cx + 18, 229, 32, mode)}
  <text x="{cx + 60}" y="241" font-family="{FONT_SANS}" font-size="15.5" font-weight="800" fill="{p['text']}">{esc(repo['name'])}</text>
  {desc_svg}
  {lang_mini_bar(repo.get("languages") or {}, cx + 18, 286, cw - 36, 4.5, mode, uid + "lb")}
  <rect x="{cx + 0.5}" y="8.5" width="{cw - 1}" height="291" rx="17.5" fill="none" stroke="url(#{uid}Rim)" stroke-width="1"/>
"""
    return svg_wrap(450, 310, f"{repo['name']} — {repo_desc(repo)}", css, defs, body)


def render_grid_button(repo: dict[str, Any], side: str, mode: str) -> str:
    p = palette(mode)
    cx = 8 if side == "left" else 7
    cw = 435
    stars = repo.get("stargazers_count", 0)
    lang = repo.get("language") or "Repo"
    uid = f"bt{repo['name'].replace('-', '')}"
    defs = card_defs_common(p, uid)

    body = f"""
  <g filter="url(#{uid}Sh)">
    <rect x="{cx}" y="2" width="{cw}" height="46" rx="13" fill="url(#{uid}CardBg)"/>
  </g>
  <rect x="{cx + 0.5}" y="2.5" width="{cw - 1}" height="45" rx="12.5" fill="none" stroke="url(#{uid}Rim)" stroke-width="1"/>
  <g transform="translate({cx + 16}, 17) scale(1)">
    <path d="{OCTOCAT_PATH}" fill="{p['gh_fill']}"/>
  </g>
  <text x="{cx + 40}" y="29.5" font-family="{FONT_SANS}" font-size="12.8" font-weight="700" fill="{p['text']}">View on GitHub</text>
  <!-- Language dot micro-label (right-anchored clear of star chip) -->
  <circle cx="{cx + cw - 72 - len(lang) * 6.5 - 8:.1f}" cy="25" r="3.4" fill="{lang_color(lang)}"/>
  <text x="{cx + cw - 70}" y="29" text-anchor="end" font-family="{FONT_MONO}" font-size="10.2" font-weight="600" fill="{p['muted']}">{esc(lang)}</text>
  <!-- Star chip -->
  <rect x="{cx + cw - 58}" y="13" width="44" height="24" rx="8" fill="{p['star_bg']}" stroke="{p['star_bd']}" stroke-width="1"/>
  {star_icon(cx + cw - 50, 18.5, 12.5, p['star'])}
  <text x="{cx + cw - 24}" y="29" text-anchor="end" font-family="{FONT_SANS}" font-size="11.8" font-weight="800" fill="{p['star_txt']}">{stars}</text>
"""
    return svg_wrap(450, 56, f"View {repo['name']} on GitHub", "", defs, body)


def render_row(repo: dict[str, Any], mode: str) -> str:
    p = palette(mode)
    stars = repo.get("stargazers_count", 0)
    lang = repo.get("language")
    strip_col = lang_color(lang)
    short_dt = format_short_date(repo.get("pushed_at", ""))
    uid = f"rw{repo['name'].replace('-', '')}"
    defs = card_defs_common(p, uid)

    if stars > 0:
        right = (
            f'<rect x="816" y="25" width="54" height="28" rx="9" fill="{p["star_bg"]}" stroke="{p["star_bd"]}" stroke-width="1"/>'
            f'{star_icon(826, 32.5, 13, p["star"])}'
            f'<text x="859" y="43.5" text-anchor="end" font-family="{FONT_SANS}" font-size="12.5" font-weight="800" fill="{p["star_txt"]}">{stars}</text>'
        )
    else:
        right = (
            f'<rect x="836" y="23" width="34" height="32" rx="10" fill="{p["surface_2"]}" stroke="{p["chip_bd"]}" stroke-width="1"/>'
            f'<text x="853" y="44" text-anchor="middle" font-family="{FONT_SANS}" font-size="14.5" font-weight="600" fill="{p["text_2"]}">&#x2197;</text>'
        )

    sub = wrap_text(repo_desc(repo), 86, 1)[0]
    body = f"""
  <g filter="url(#{uid}Sh)">
    <rect x="8" y="6" width="884" height="66" rx="15" fill="url(#{uid}CardBg)"/>
  </g>
  <rect x="8" y="21" width="3.5" height="36" rx="1.7" fill="{strip_col}"/>
  <rect x="8.5" y="6.5" width="883" height="65" rx="14.5" fill="none" stroke="url(#{uid}Rim)" stroke-width="1"/>
  {lang_badge_svg(lang, 26, 22, 34, mode)}
  <text x="74" y="36" font-family="{FONT_SANS}" font-size="15.5" font-weight="800" fill="{p['text']}">{esc(repo['name'])}</text>
  <text x="74" y="54" font-family="{FONT_SANS}" font-size="11.8" font-weight="400" fill="{p['muted']}">{esc(sub)}</text>
  <!-- Updated pill -->
  <rect x="720" y="27" width="84" height="24" rx="12" fill="{p['chip_bg']}" stroke="{p['chip_bd']}" stroke-width="1"/>
  <text x="762" y="42.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{p['muted']}">{esc(short_dt)}</text>
  {right}
"""
    return svg_wrap(900, 78, f"{repo['name']} — {repo['full_name']}", "", defs, body)


def render_stack_bar(repos: dict[str, dict[str, Any]], mode: str) -> str:
    """Museum-grade proportional language composition bento across featured codebase."""
    p = palette(mode)
    agg: dict[str, int] = {}
    for r in repos.values():
        for k, v in (r.get("languages") or {}).items():
            agg[k] = agg.get(k, 0) + int(v)
    total = sum(agg.values()) or 1
    top = sorted(agg.items(), key=lambda kv: -kv[1])[:6]

    bar_x, bar_y, bar_w, bar_h = 30, 56, 840, 14
    segs = []
    cur_x = bar_x
    for idx, (lname, val) in enumerate(top):
        sw = (val / total) * bar_w if idx < len(top) - 1 else (bar_x + bar_w - cur_x)
        if sw < 2:
            continue
        segs.append(
            f'<rect x="{cur_x:.1f}" y="{bar_y}" width="{sw:.1f}" height="{bar_h}" fill="{lang_color(lname)}"/>'
        )
        cur_x += sw

    legend = []
    lx = 30
    for lname, val in top:
        pct = val * 100 / total
        pct_str = f"{pct:.1f}%" if pct >= 1 else "<1%"
        lw = max(92, len(lname) * 6.8 + len(pct_str) * 6.8 + 38)
        if lx + lw > 875:
            break
        legend.append(
            f'<rect x="{lx:.1f}" y="86" width="{lw:.1f}" height="28" rx="14" fill="{p["surface_2"]}" stroke="{p["chip_bd"]}" stroke-width="1"/>'
            f'<circle cx="{lx + 14:.1f}" cy="100" r="4" fill="{lang_color(lname)}"/>'
            f'<text x="{lx + 24:.1f}" y="104" font-family="{FONT_SANS}" font-size="11.2" font-weight="700" fill="{p["text"]}">{esc(lname)}</text>'
            f'<text x="{lx + lw - 12:.1f}" y="104" text-anchor="end" font-family="{FONT_MONO}" font-size="10.2" font-weight="600" fill="{p["muted"]}">{esc(pct_str)}</text>'
        )
        lx += lw + 10

    defs = (
        card_defs_common(p, "sk")
        + f'\n  <clipPath id="skClip"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="7"/></clipPath>'
    )
    body = f"""
  <g filter="url(#skSh)">
    <rect x="8" y="6" width="884" height="128" rx="18" fill="url(#skCardBg)"/>
  </g>
  <rect x="8.5" y="6.5" width="883" height="127" rx="17.5" fill="none" stroke="url(#skRim)" stroke-width="1"/>
  <text x="30" y="37" font-family="{FONT_SANS}" font-size="14" font-weight="800" fill="{p['text']}">Codebase Language Footprint</text>
  <text x="870" y="37" text-anchor="end" font-family="{FONT_MONO}" font-size="10.2" font-weight="600" fill="{p['muted']}">ACROSS {len(repos)} SHOWCASED REPOS</text>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="7" fill="{p['track']}"/>
  <g clip-path="url(#skClip)">{"".join(segs)}</g>
  {"".join(legend)}
"""
    return svg_wrap(900, 142, "Codebase Language Footprint", "", defs, body)


def render_dock_btn(kind: str, label: str, sub: str, mode: str, pos: str) -> str:
    """Three-column sculpted glass footer dock pills aligned to 900px."""
    p = palette(mode)
    if pos == "left":
        bx, bw = 8, 285
    elif pos == "mid":
        bx, bw = 7, 286
    else:
        bx, bw = 7, 285

    primary = kind == "github"
    uid = f"dk{kind}"
    defs = card_defs_common(p, uid)
    if primary:
        fill = f"url(#{uid}Pill)"
        rim = p["pill_rim"]
        fg = p["pill_txt"]
        ic_fg = p["pill_icon"]
        sub_fg = "#cbd5e1"
        defs += f"""
  <linearGradient id="{uid}Pill" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{p['pill_a']}"/>
    <stop offset="100%" stop-color="{p['pill_b']}"/>
  </linearGradient>"""
    else:
        fill = f"url(#{uid}CardBg)"
        rim = f"url(#{uid}Rim)"
        fg = p["text"]
        ic_fg = p["gh_fill"]
        sub_fg = p["muted"]

    if kind == "github":
        icon = (
            f'<g transform="translate({bx + 26}, 23) scale(1.625)">'
            f'<path d="{OCTOCAT_PATH}" fill="{ic_fg}"/></g>'
        )
    elif kind == "repos":
        icon = (
            f'<rect x="{bx + 24}" y="22" width="28" height="28" rx="8" fill="{p["surface_2"]}" stroke="{p["chip_bd"]}" stroke-width="1"/>'
            f'<rect x="{bx + 31}" y="29" width="6" height="6" rx="1.5" fill="{p["eyebrow"]}"/>'
            f'<rect x="{bx + 39}" y="29" width="6" height="6" rx="1.5" fill="{p["glow_2"]}"/>'
            f'<rect x="{bx + 31}" y="37" width="6" height="6" rx="1.5" fill="{p["glow_2"]}"/>'
            f'<rect x="{bx + 39}" y="37" width="6" height="6" rx="1.5" fill="{p["eyebrow"]}"/>'
        )
    else:
        icon = (
            f'<rect x="{bx + 24}" y="22" width="28" height="28" rx="8" fill="#7F52FF"/>'
            f'<text x="{bx + 38}" y="40.5" text-anchor="middle" font-family="{FONT_SANS}" font-size="11" font-weight="800" fill="#ffffff">KT</text>'
        )

    body = f"""
  <g filter="url(#{uid}Sh)">
    <rect x="{bx}" y="8" width="{bw}" height="56" rx="15" fill="{fill}"/>
  </g>
  <rect x="{bx + 0.5}" y="8.5" width="{bw - 1}" height="55" rx="14.5" fill="none" stroke="{rim}" stroke-width="1"/>
  {icon}
  <text x="{bx + 66}" y="33" font-family="{FONT_SANS}" font-size="14.5" font-weight="800" fill="{fg}">{esc(label)}</text>
  <text x="{bx + 66}" y="49" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{sub_fg}">{esc(sub)}</text>
  <text x="{bx + bw - 22}" y="41" text-anchor="end" font-family="{FONT_SANS}" font-size="14.5" font-weight="600" fill="{sub_fg}">&#x2197;</text>
"""
    return svg_wrap(300, 74, label, "", defs, body)


def render_footer_sig(mode: str) -> str:
    p = palette(mode)
    body = (
        f'<text x="450" y="25" text-anchor="middle" font-family="{FONT_MONO}" '
        f'font-size="10.2" font-weight="500" letter-spacing="0.6" fill="{p["muted"]}">'
        f'@{esc(USERNAME)}  &#x00B7;  SELF-HOSTED PORTFOLIO SVGs  &#x00B7;  LIVE SYNCED VIA GITHUB ACTIONS</text>'
    )
    return svg_wrap(900, 38, f"{USERNAME} footer", "", "", body)


# ─── README MARKDOWN BUILDER ───────────────────────────────────────────────────
def pic(asset_base: str, alt: str, width: str = "100%") -> str:
    light = f"assets/portfolio/{asset_base}-light.svg"
    dark = f"assets/portfolio/{asset_base}-dark.svg"
    return (
        f'<picture>'
        f'<source media="(prefers-color-scheme: light)" srcset="{light}" />'
        f'<img src="{dark}" width="{width}" align="top" alt="{esc(alt)}" />'
        f'</picture>'
    )


def build_readme(user: dict[str, Any], repos: dict[str, dict[str, Any]]) -> str:
    name = user.get("name") or DISPLAY_NAME_FALLBACK
    feat = repos[FEATURED_REPO]
    g0, g1, g2, g3 = (repos[r] for r in GRID_REPOS)
    more_items = [repos[r] for r in MORE_REPOS]

    def rlink(repo: dict[str, Any], asset_base: str, alt: str, width: str) -> str:
        return f'<a href="https://github.com/{repo["full_name"]}">{pic(asset_base, alt, width)}</a>'

    more_rows_md = "\n".join(
        rlink(r, f"row-{r['name']}", f"{r['name']} — {r['full_name']}", "100%")
        for r in more_items
    )

    return f"""<!-- VarshuDev Portfolio README v2 — generated by scripts/generate_portfolio.py -->
<!-- Self-hosted animated SVGs adapting automatically to GitHub Light & Dark mode. -->

<p align="center">
{pic("hero", f"{name} — @{USERNAME}", "100%")}
<a href="https://github.com/{USERNAME}?tab=repositories">{pic("bar", f"github.com/{USERNAME} — See all repositories", "100%")}</a>
</p>

<p align="center">
{pic("title-projects", "Projects", "100%")}
{rlink(feat, f"feature-{feat['name']}", f"{feat['name']}: {repo_desc(feat)}", "100%")}
{rlink(g0, f"card-{g0['name']}", f"{g0['name']}: {repo_desc(g0)}", "50%")}{rlink(g1, f"card-{g1['name']}", f"{g1['name']}: {repo_desc(g1)}", "50%")}
{rlink(g0, f"btn-{g0['name']}", f"View {g0['name']} on GitHub", "50%")}{rlink(g1, f"btn-{g1['name']}", f"View {g1['name']} on GitHub", "50%")}
{rlink(g2, f"card-{g2['name']}", f"{g2['name']}: {repo_desc(g2)}", "50%")}{rlink(g3, f"card-{g3['name']}", f"{g3['name']}: {repo_desc(g3)}", "50%")}
{rlink(g2, f"btn-{g2['name']}", f"View {g2['name']} on GitHub", "50%")}{rlink(g3, f"btn-{g3['name']}", f"View {g3['name']} on GitHub", "50%")}
</p>

<p align="center">
{pic("title-more", "More projects", "100%")}
{more_rows_md}
</p>

<p align="center">
{pic("title-stack", "Codebase Footprint", "100%")}
{pic("stack-bar", "Codebase Language Footprint", "100%")}
</p>

<p align="center">
<a href="https://github.com/{USERNAME}">{pic("dock-github", f"{USERNAME} on GitHub", "33.33%")}</a><a href="https://github.com/{USERNAME}?tab=repositories">{pic("dock-repos", "All Repositories", "33.33%")}</a><a href="https://github.com/{USERNAME}/{FEATURED_REPO}">{pic("dock-flagship", FEATURED_REPO, "33.33%")}</a>
{pic("footer-sig", f"{USERNAME} — Live synced", "100%")}
</p>
"""


# ─── MAIN ──────────────────────────────────────────────────────────────────────
def main() -> None:
    parser = argparse.ArgumentParser(description="Generate v2 Chromatic Depth Portfolio SVGs.")
    parser.add_argument("--offline", action="store_true", help="Use built-in snapshot.")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    out_dir = repo_root / "assets" / "portfolio"
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"Generating v2 Chromatic Depth Portfolio SVGs for @{USERNAME}...")
    user, repos, total_stars = load_data(args.offline)
    pub_repos = max(0, int(user.get("public_repos", 0)) - 1)

    written = 0

    def save(name: str, content: str) -> None:
        nonlocal written
        (out_dir / name).write_text(content, encoding="utf-8")
        written += 1

    grid_specs = [
        (GRID_REPOS[0], "left", "waveform"),
        (GRID_REPOS[1], "right", "pills"),
        (GRID_REPOS[2], "left", "matrix"),
        (GRID_REPOS[3], "right", "mindmap"),
    ]

    for mode in ("dark", "light"):
        save(f"hero-{mode}.svg", render_hero(user, total_stars, mode))
        save(f"bar-{mode}.svg", render_bar(user, mode))
        save(f"title-projects-{mode}.svg", render_title("01", "SELECTED WORK", "Projects", mode))
        save(f"feature-{FEATURED_REPO}-{mode}.svg", render_feature(repos[FEATURED_REPO], mode))

        for rname, side, scene in grid_specs:
            save(f"card-{rname}-{mode}.svg", render_grid_card(repos[rname], side, scene, mode))
            save(f"btn-{rname}-{mode}.svg", render_grid_button(repos[rname], side, mode))

        save(f"title-more-{mode}.svg", render_title("02", "RECENT & RELEASES", "More projects", mode))
        for rname in MORE_REPOS:
            save(f"row-{rname}-{mode}.svg", render_row(repos[rname], mode))

        save(f"title-stack-{mode}.svg", render_title("03", "STACK TELEMETRY", "Codebase Footprint", mode))
        save(f"stack-bar-{mode}.svg", render_stack_bar(repos, mode))

        save(f"dock-github-{mode}.svg", render_dock_btn("github", "GitHub", f"@{USERNAME}", mode, "left"))
        save(f"dock-repos-{mode}.svg", render_dock_btn("repos", "Repositories", f"{pub_repos} public repos", mode, "mid"))
        save(f"dock-flagship-{mode}.svg", render_dock_btn("flagship", FEATURED_REPO, "Flagship suite", mode, "right"))
        save(f"footer-sig-{mode}.svg", render_footer_sig(mode))

    readme_path = repo_root / "README.md"
    readme_path.write_text(build_readme(user, repos), encoding="utf-8")

    print(f"[OK] Wrote {written} SVG assets to {out_dir}")
    print(f"[OK] Updated {readme_path}")


if __name__ == "__main__":
    main()
