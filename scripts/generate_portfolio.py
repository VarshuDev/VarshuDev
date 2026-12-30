"""
VarshuDev // Portfolio README SVG Generator
===========================================
Generates a complete set of self-hosted, animated, Light & Dark adaptive SVG
cards inspired by a modern editorial portfolio README layout — zero external
image services, zero watermarks, zero subscription required.

Fetches live user & repository metadata from the GitHub REST API (or falls
back cleanly to cached snapshot values when offline).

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
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

# ─── CONFIG ────────────────────────────────────────────────────────────────────
USERNAME = "VarshuDev"
DISPLAY_NAME_FALLBACK = "Varshan Gowda"
FEATURED_REPO = "A1Swaara"
GRID_REPOS = ["tapbot", "zen-pipe", "tinylink", "folio"]
MORE_REPOS = ["A1Swaara_apk", "easytest-ota", "sonicdrop"]

# Optional crisp subtitles for repos whose GitHub description field is empty.
# Repos with a GitHub description always use the live description.
DESC_OVERRIDES: dict[str, str] = {
    "tapbot": "Decentralized on-device Telegram bot runner, hardware commander & edge bot store.",
}

# Language visual metadata (color, short badge text, dark-text flag)
LANG_META: dict[str, tuple[str, str, bool]] = {
    "TypeScript": ("#3178C6", "TS", False),
    "JavaScript": ("#F7DF1E", "JS", True),
    "Kotlin": ("#7F52FF", "KT", False),
    "Python": ("#3776AB", "PY", False),
    "HTML": ("#E34F26", "HT", False),
    "CSS": ("#663399", "CS", False),
    "Go": ("#00ADD8", "GO", False),
    "Rust": ("#DEA584", "RS", True),
    "C++": ("#00599C", "C+", False),
    "Shell": ("#4EAA25", "SH", False),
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

# Crisp 5x7 dot-matrix glyphs for terminal banner scene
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

# Official GitHub Octocat 16x16 silhouette path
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


# ─── THEME PALETTES ────────────────────────────────────────────────────────────
def palette(mode: str) -> dict[str, str]:
    if mode == "light":
        return {
            "card": "#f6f8fa",
            "card_alt": "#ffffff",
            "card_hover": "#eef1f5",
            "hero_a": "#ffffff",
            "hero_b": "#f0f3f7",
            "border": "#d0d7de",
            "border_subtle": "#e2e7ed",
            "text": "#1f2328",
            "muted": "#59636e",
            "subtle": "#6e7781",
            "dot": "#1f2328",
            "icon_bg": "#eaeef2",
            "star": "#bf8700",
            "gh_fill": "#1f2328",
            "btn_bg": "#f6f8fa",
            "pill_bg": "#1f2328",
            "pill_text": "#ffffff",
            "pill_icon": "#ffffff",
            "badge_bg": "#ffffff",
        }
    return {
        "card": "#0d1117",
        "card_alt": "#161b22",
        "card_hover": "#1c2129",
        "hero_a": "#161b22",
        "hero_b": "#0d1117",
        "border": "#21262d",
        "border_subtle": "#30363d",
        "text": "#f0f6fc",
        "muted": "#8b949e",
        "subtle": "#6e7681",
        "dot": "#f0f6fc",
        "icon_bg": "#21262d",
        "star": "#e3b341",
        "gh_fill": "#f0f6fc",
        "btn_bg": "#161b22",
        "pill_bg": "#161b22",
        "pill_text": "#f0f6fc",
        "pill_icon": "#f0f6fc",
        "badge_bg": "#161b22",
    }


# ─── HELPERS ───────────────────────────────────────────────────────────────────
def esc(text: str) -> str:
    return html.escape(text, quote=True)


def wrap_text(text: str, max_chars: int, max_lines: int) -> list[str]:
    """Word-wrap text cleanly with ellipsis if truncated past max_lines."""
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
            last = last[: max_chars - 1].rstrip(" ,.;:-")
        if not last.endswith("…"):
            last = last.rstrip(" .") + "…"
        lines[-1] = last
    return lines


def format_push_date(iso_str: str) -> str:
    try:
        dt = datetime.datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        return dt.strftime("%b %d, %Y").replace(" 0", " ")
    except Exception:
        return "Recently"


def lang_badge_svg(lang: str | None, x: float, y: float, size: float, mode: str) -> str:
    """Render a crisp rounded-square language icon or GitHub Octocat icon."""
    p = palette(mode)
    r = round(size * 0.24, 1)
    if lang and lang in LANG_META:
        bg, code, dark_txt = LANG_META[lang]
        fg = "#111827" if dark_txt else "#ffffff"
        fs = round(size * 0.44, 1)
        ty = round(y + size * 0.66, 1)
        return (
            f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{r}" fill="{bg}"/>'
            f'<text x="{x + size / 2}" y="{ty}" text-anchor="middle" '
            f'font-family="{FONT_SANS}" font-size="{fs}" font-weight="800" fill="{fg}">{esc(code)}</text>'
        )
    # Fallback: Octocat inside rounded tile
    scale = (size * 0.64) / 16.0
    ox = x + (size - 16 * scale) / 2
    oy = y + (size - 16 * scale) / 2
    return (
        f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{r}" fill="{p["icon_bg"]}"/>'
        f'<g transform="translate({ox:.2f},{oy:.2f}) scale({scale:.3f})">'
        f'<path d="{OCTOCAT_PATH}" fill="{p["gh_fill"]}"/></g>'
    )


def star_icon(x: float, y: float, size: float, color: str) -> str:
    scale = size / 16.0
    return (
        f'<g transform="translate({x:.2f},{y:.2f}) scale({scale:.3f})">'
        f'<path d="{STAR_PATH}" fill="{color}"/></g>'
    )


def repo_desc(repo: dict[str, Any]) -> str:
    name = repo["name"]
    return (repo.get("description") or DESC_OVERRIDES.get(name) or repo["full_name"]).strip()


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
        "User-Agent": "VarshuDev-Portfolio-Generator",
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


def load_data(offline: bool) -> tuple[dict[str, Any], dict[str, dict[str, Any]]]:
    if offline:
        print("  [mode] Offline snapshot")
        return SNAPSHOT_USER, SNAPSHOT_REPOS

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    user = dict(SNAPSHOT_USER)
    repos: dict[str, dict[str, Any]] = {k: dict(v) for k, v in SNAPSHOT_REPOS.items()}

    try:
        live_user = gh_get(f"https://api.github.com/users/{USERNAME}", token)
        user.update(live_user)
        needed = [FEATURED_REPO, *GRID_REPOS, *MORE_REPOS]
        for rname in needed:
            try:
                rd = gh_get(f"https://api.github.com/repos/{USERNAME}/{rname}", token)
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
        print(f"  [live] Fetched profile + {len(needed)} repos from GitHub API")
    except (urllib.error.URLError, TimeoutError, Exception) as e:
        print(f"  [warn] GitHub API unavailable ({e}); using built-in snapshot")

    return user, repos


# ─── SVG GENERATORS ────────────────────────────────────────────────────────────
def top_rounded_path(x: float, y: float, w: float, h: float, r: float) -> str:
    """SVG path for a rectangle rounded only on its top-left and top-right corners."""
    return (
        f"M {x + r},{y} H {x + w - r} A {r},{r} 0 0 1 {x + w},{y + r} "
        f"V {y + h} H {x} V {y + r} A {r},{r} 0 0 1 {x + r},{y} Z"
    )


def render_hero(user: dict[str, Any], mode: str) -> str:
    p = palette(mode)
    name = user.get("name") or DISPLAY_NAME_FALLBACK
    location = user.get("location") or ""
    primary_sub = "Systems & TypeScript Developer"
    if location:
        primary_sub = f"{primary_sub}, {location}"
    followers = user.get("followers", 0)
    pub_repos = max(0, int(user.get("public_repos", 0)) - 1)  # exclude profile repo
    stats_line = f"{pub_repos} repositories  ·  {followers} followers  ·  @{USERNAME}"

    # Halftone sweeping wave dots on the right half (clear of the title text)
    dots = []
    cols, rows = 22, 11
    for c in range(cols):
        cx = 432 + c * 21
        t = c / (cols - 1)
        wave_y = 104 + 44 * math.sin(t * 2.4 - 0.35)
        for r in range(rows):
            cy = 18 + r * 17.5
            dist = abs(cy - wave_y)
            fade_x = max(0.0, (t - 0.02) / 0.98)
            strength = max(0.0, 1.0 - dist / 98.0) * (0.30 + 0.70 * fade_x)
            if strength < 0.14:
                continue
            rad = 1.1 + strength * 5.2
            op = (0.08 + strength * 0.62) if mode == "dark" else (0.05 + strength * 0.24)
            delay = -round(c * 0.18 + r * 0.08, 2)
            cls = "dot-a" if (c + r) % 2 == 0 else "dot-b"
            dots.append(
                f'<circle class="{cls}" cx="{cx:.1f}" cy="{cy:.1f}" r="{rad:.2f}" '
                f'fill="{p["dot"]}" fill-opacity="{op:.2f}" style="animation-delay:{delay}s"/>'
            )

    defs = f"""
  <linearGradient id="heroBg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{p['hero_a']}"/>
    <stop offset="100%" stop-color="{p['hero_b']}"/>
  </linearGradient>
  <clipPath id="heroClip">
    <rect x="8" y="8" width="884" height="196" rx="16"/>
  </clipPath>"""

    css = """
  .dot-a, .dot-b {
    transform-box: fill-box;
    transform-origin: center;
    animation: pulseDot 4.4s ease-in-out infinite;
  }
  .dot-b { animation-duration: 5.2s; }
  .live-dot { animation: livePing 2.4s ease-in-out infinite; }
  @keyframes pulseDot {
    0%, 100% { transform: scale(1); }
    50% { transform: scale(0.76); }
  }
  @keyframes livePing {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.35; }
  }"""

    body = f"""
  <rect x="8" y="8" width="884" height="196" rx="16" fill="url(#heroBg)" stroke="{p['border']}" stroke-width="1"/>
  <g clip-path="url(#heroClip)">
    {"".join(dots)}
    <rect x="8" y="8" width="460" height="196" fill="url(#heroBg)" fill-opacity="0.18"/>
  </g>
  <!-- Subtle status pill -->
  <rect x="44" y="42" width="128" height="24" rx="12" fill="{p['card_alt']}" fill-opacity="0.82" stroke="{p['border_subtle']}" stroke-width="1"/>
  <circle class="live-dot" cx="58" cy="54" r="3.5" fill="#2ea043"/>
  <text x="69" y="58" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" fill="{p['muted']}">@{esc(USERNAME)}</text>

  <!-- Main Heading -->
  <text x="44" y="114" font-family="{FONT_SANS}" font-size="48" font-weight="800" letter-spacing="-1.6" fill="{p['text']}">{esc(name)}</text>
  <text x="45" y="146" font-family="{FONT_SANS}" font-size="17" font-weight="400" fill="{p['muted']}">{esc(primary_sub)}</text>
  <text x="45" y="176" font-family="{FONT_MONO}" font-size="12" font-weight="500" fill="{p['subtle']}">{esc(stats_line)}</text>
"""
    return svg_wrap(900, 212, f"{name} — GitHub Profile", css, defs, body)


def render_bar(user: dict[str, Any], mode: str) -> str:
    p = palette(mode)
    pub_repos = max(0, int(user.get("public_repos", 0)) - 1)
    url_label = f"github.com/{USERNAME}"
    sub_label = f"See all {pub_repos} repositories"

    css = """
  .arrow { transition: transform 0.2s ease; }"""

    body = f"""
  <rect x="8" y="4" width="884" height="60" rx="14" fill="{p['card']}" stroke="{p['border']}" stroke-width="1"/>
  <g transform="translate(26, 20) scale(1.75)">
    <path d="{OCTOCAT_PATH}" fill="{p['gh_fill']}"/>
  </g>
  <text x="68" y="31" font-family="{FONT_SANS}" font-size="15.5" font-weight="700" fill="{p['text']}">{esc(url_label)}</text>
  <text x="68" y="50" font-family="{FONT_SANS}" font-size="12.5" font-weight="400" fill="{p['muted']}">{esc(sub_label)}</text>
  <text x="868" y="40" text-anchor="end" font-family="{FONT_SANS}" font-size="17" font-weight="500" fill="{p['muted']}">&#x2197;</text>
"""
    return svg_wrap(900, 68, f"{url_label} — {sub_label}", css, "", body)


def render_title(title: str, mode: str) -> str:
    p = palette(mode)
    body = (
        f'<text x="12" y="37" font-family="{FONT_SANS}" font-size="23" font-weight="800" '
        f'letter-spacing="-0.5" fill="{p["text"]}">{esc(title)}</text>'
    )
    return svg_wrap(900, 50, title, "", "", body)


def render_feature(repo: dict[str, Any], mode: str) -> str:
    p = palette(mode)
    name = repo["name"]
    desc = repo_desc(repo)
    stars = repo.get("stargazers_count", 0)
    langs = list((repo.get("languages") or {}).keys())[:4]
    if not langs and repo.get("language"):
        langs = [repo["language"]]
    headline_lines = wrap_text(desc, 26, 3)
    footer_lines = wrap_text(desc, 120, 1)

    # Build pill badges for "Built with"
    pill_svg = []
    px, py = 468, 74
    for lang in langs:
        pw = max(62, len(lang) * 7.8 + 28)
        if px + pw > 740:
            px = 468
            py += 30
        dot_color = LANG_META.get(lang, ("#64748b", "", False))[0]
        pill_svg.append(
            f'<rect x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="23" rx="11.5" '
            f'fill="#f4f1ea" stroke="#e4dfd4" stroke-width="1"/>'
            f'<circle cx="{px + 12:.1f}" cy="{py + 11.5:.1f}" r="3.6" fill="{dot_color}"/>'
            f'<text x="{px + 21:.1f}" y="{py + 15.5:.1f}" font-family="{FONT_SANS}" '
            f'font-size="11.5" font-weight="600" fill="#1e1b18">{esc(lang)}</text>'
        )
        px += pw + 7

    defs = f"""
  <linearGradient id="featOrange" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#ff6a33"/>
    <stop offset="55%" stop-color="#f74c1f"/>
    <stop offset="100%" stop-color="#dc3516"/>
  </linearGradient>
  <clipPath id="featScene">
    <path d="{top_rounded_path(8, 8, 884, 256, 16)}"/>
  </clipPath>
  <filter id="paperShadow" x="-10%" y="-15%" width="125%" height="145%">
    <feDropShadow dx="0" dy="16" stdDeviation="16" flood-color="#450a0a" flood-opacity="0.32"/>
  </filter>"""

    css = """
  .sheet {
    transform-box: fill-box;
    transform-origin: center;
    animation: floatSheet 6.5s ease-in-out infinite;
  }
  .orb {
    animation: driftOrb 8s ease-in-out infinite;
  }
  @keyframes floatSheet {
    0%, 100% { transform: rotate(-1.6deg) translateY(0px); }
    50% { transform: rotate(-0.6deg) translateY(-5px); }
  }
  @keyframes driftOrb {
    0%, 100% { transform: translate(0px, 0px); opacity: 0.16; }
    50% { transform: translate(14px, -8px); opacity: 0.25; }
  }"""

    # Subtle ruled notebook lines on left half of the cream sheet
    rule_lines = "".join(
        f'<line x1="170" y1="{y}" x2="426" y2="{y}" stroke="#e9e2d4" stroke-width="1"/>'
        for y in (160, 180, 200)
    )
    hl_svg = ""
    for idx, line in enumerate(headline_lines):
        hl_svg += (
            f'<text x="170" y="{88 + idx * 22}" font-family="{FONT_SANS}" '
            f'font-size="16" font-weight="800" letter-spacing="-0.3" fill="#181615">{esc(line)}</text>'
        )

    star_lbl = f"{stars} star" if stars == 1 else f"{stars} stars"

    body = f"""
  <!-- Card Frame -->
  <rect x="8" y="8" width="884" height="330" rx="16" fill="{p['card']}" stroke="{p['border']}" stroke-width="1"/>
  <!-- Vivid Editorial Scene -->
  <g clip-path="url(#featScene)">
    <rect x="8" y="8" width="884" height="256" fill="url(#featOrange)"/>
    <circle class="orb" cx="120" cy="40" r="140" fill="#ffd6a5" fill-opacity="0.16"/>
    <circle class="orb" cx="830" cy="240" r="170" fill="#7c1d0a" fill-opacity="0.22" style="animation-delay:-3s"/>
    <!-- Decorative crisp dots -->
    <g fill="#ffffff" fill-opacity="0.2">
      <circle cx="54" cy="46" r="2.2"/><circle cx="72" cy="46" r="2.2"/><circle cx="90" cy="46" r="2.2"/>
      <circle cx="54" cy="64" r="2.2"/><circle cx="72" cy="64" r="2.2"/><circle cx="90" cy="64" r="2.2"/>
      <circle cx="810" cy="46" r="2.2"/><circle cx="828" cy="46" r="2.2"/><circle cx="846" cy="46" r="2.2"/>
    </g>

    <!-- Tilted Cream Paper Mockup -->
    <g class="sheet" filter="url(#paperShadow)">
      <rect x="138" y="34" width="624" height="196" rx="14" fill="#fbfaf6" stroke="#ede7da" stroke-width="1"/>
      <line x1="448" y1="54" x2="448" y2="210" stroke="#e9e2d4" stroke-width="1"/>
      <!-- Left: Editorial excerpt -->
      <text x="172" y="60" font-family="{FONT_MONO}" font-size="10" font-weight="700" letter-spacing="1.2" fill="#d9481f">FEATURED PROJECT</text>
      {hl_svg}
      {rule_lines}
      <!-- Right: Built with pills & CTA -->
      <text x="468" y="59" font-family="{FONT_MONO}" font-size="10" font-weight="700" letter-spacing="0.8" fill="#78716c">BUILT WITH</text>
      {"".join(pill_svg)}
      <rect x="468" y="156" width="132" height="32" rx="8" fill="#181615"/>
      <text x="534" y="176" text-anchor="middle" font-family="{FONT_SANS}" font-size="12" font-weight="700" fill="#ffffff">View on GitHub</text>
      {star_icon(614, 165, 13, "#d97706")}
      <text x="632" y="176" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="#1c1917">{esc(star_lbl)}</text>
    </g>
  </g>
  <!-- Bottom Footer Bar -->
  <line x1="8" y1="264" x2="892" y2="264" stroke="{p['border']}" stroke-width="1"/>
  {lang_badge_svg(repo.get("language"), 28, 282, 34, mode)}
  <text x="74" y="297" font-family="{FONT_SANS}" font-size="17" font-weight="800" fill="{p['text']}">{esc(name)}</text>
  <text x="872" y="297" text-anchor="end" font-family="{FONT_SANS}" font-size="12.5" font-weight="600" fill="{p['muted']}">View on GitHub &#x2197;</text>
  <text x="74" y="317" font-family="{FONT_SANS}" font-size="12.5" font-weight="400" fill="{p['muted']}">{esc(footer_lines[0] if footer_lines else repo['full_name'])}</text>
"""
    return svg_wrap(900, 346, f"{name}: {desc}", css, defs, body)


def scene_waveform(repo: dict[str, Any], card_x: int, card_w: int) -> tuple[str, str, str]:
    """Deep indigo-violet scene with animated electric lime equalizer waveform bars."""
    defs = f"""
  <linearGradient id="waveBg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#19133d"/>
    <stop offset="60%" stop-color="#271d61"/>
    <stop offset="100%" stop-color="#35207c"/>
  </linearGradient>
  <linearGradient id="barGrad" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#e5ff4d"/>
    <stop offset="100%" stop-color="#9ee619"/>
  </linearGradient>
  <clipPath id="sceneClip">
    <path d="{top_rounded_path(card_x, 8, card_w, 184, 14)}"/>
  </clipPath>"""

    css = """
  .eq {
    transform-box: fill-box;
    transform-origin: bottom center;
    animation: eqPulse 1.8s ease-in-out infinite;
  }
  @keyframes eqPulse {
    0%, 100% { transform: scaleY(0.45); opacity: 0.85; }
    50% { transform: scaleY(1); opacity: 1; }
  }"""

    heights = [
        24, 42, 34, 62, 48, 86, 66, 98, 72, 54,
        104, 80, 46, 68, 92, 60, 40, 76, 88, 52,
        64, 38, 70, 44, 30, 56, 36, 22,
    ]
    bars = []
    start_x = card_x + 28
    step = (card_w - 56) / len(heights)
    for i, bh in enumerate(heights):
        bx = start_x + i * step
        by = 178 - bh
        delay = -round((i * 0.13) % 1.8, 2)
        dur = round(1.35 + (i % 5) * 0.18, 2)
        bars.append(
            f'<rect class="eq" x="{bx:.1f}" y="{by:.1f}" width="6.5" height="{bh}" rx="3.2" '
            f'fill="url(#barGrad)" style="animation-delay:{delay}s;animation-duration:{dur}s"/>'
        )

    body = f"""
  <g clip-path="url(#sceneClip)">
    <rect x="{card_x}" y="8" width="{card_w}" height="184" fill="url(#waveBg)"/>
    <circle cx="{card_x + card_w - 40}" cy="34" r="90" fill="#a855f7" fill-opacity="0.2"/>
    <text x="{card_x + 24}" y="42" font-family="{FONT_MONO}" font-size="13.5" font-weight="700" fill="#f8fafc">{esc(repo['full_name'])}</text>
    <text x="{card_x + 24}" y="61" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" fill="#c4b5fd">LIVE DAEMON SIGNAL</text>
    {"".join(bars)}
  </g>"""
    return defs, css, body


def scene_pills(repo: dict[str, Any], card_x: int, card_w: int) -> tuple[str, str, str]:
    """Golden-yellow scene with three floating rounded repo stat pills."""
    stars = repo.get("stargazers_count", 0)
    star_word = "star" if stars == 1 else "stars"
    pushed = format_push_date(repo.get("pushed_at", ""))
    lang = repo.get("language") or "Code"
    lbg, lcode, dark_txt = LANG_META.get(lang, ("#334155", lang[:2].upper(), False))
    lfg = "#111827" if dark_txt else "#ffffff"

    defs = f"""
  <linearGradient id="goldBg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#ffd83b"/>
    <stop offset="100%" stop-color="#eab308"/>
  </linearGradient>
  <clipPath id="sceneClip">
    <path d="{top_rounded_path(card_x, 8, card_w, 184, 14)}"/>
  </clipPath>
  <filter id="pillSh" x="-10%" y="-20%" width="120%" height="150%">
    <feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#713f12" flood-opacity="0.22"/>
  </filter>"""

    css = """
  .sp1, .sp2, .sp3 { animation: floatPill 4.6s ease-in-out infinite; }
  .sp2 { animation-delay: -1.5s; }
  .sp3 { animation-delay: -3.0s; }
  @keyframes floatPill {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-4px); }
  }"""

    cx = card_x + (card_w - 256) / 2
    body = f"""
  <g clip-path="url(#sceneClip)">
    <rect x="{card_x}" y="8" width="{card_w}" height="184" fill="url(#goldBg)"/>
    <circle cx="{card_x + 40}" cy="170" r="85" fill="#fef08a" fill-opacity="0.32"/>
    <circle cx="{card_x + card_w - 30}" cy="24" r="70" fill="#ca8a04" fill-opacity="0.2"/>

    <g class="sp1" filter="url(#pillSh)">
      <rect x="{cx - 10:.1f}" y="27" width="256" height="42" rx="12" fill="#fffdf5"/>
      {star_icon(cx + 8, 39, 17, "#d97706")}
      <text x="{cx + 34:.1f}" y="46" font-family="{FONT_SANS}" font-size="13.5" font-weight="800" fill="#18181b">{stars} {star_word}</text>
      <text x="{cx + 34:.1f}" y="61" font-family="{FONT_SANS}" font-size="10.5" fill="#71717a">on GitHub</text>
    </g>

    <g class="sp2" filter="url(#pillSh)">
      <rect x="{cx + 12:.1f}" y="79" width="256" height="42" rx="12" fill="#fffdf5"/>
      <text x="{cx + 32:.1f}" y="106" font-family="{FONT_SANS}" font-size="17" font-weight="800" fill="#16a34a">&#x2191;</text>
      <text x="{cx + 54:.1f}" y="98" font-family="{FONT_SANS}" font-size="13.5" font-weight="800" fill="#18181b">Last push</text>
      <text x="{cx + 54:.1f}" y="113" font-family="{FONT_SANS}" font-size="10.5" fill="#71717a">{esc(pushed)}</text>
    </g>

    <g class="sp3" filter="url(#pillSh)">
      <rect x="{cx - 6:.1f}" y="131" width="256" height="42" rx="12" fill="#fffdf5"/>
      <rect x="{cx + 12:.1f}" y="141" width="22" height="22" rx="6" fill="{lbg}"/>
      <text x="{cx + 23:.1f}" y="156" text-anchor="middle" font-family="{FONT_SANS}" font-size="9.5" font-weight="800" fill="{lfg}">{esc(lcode)}</text>
      <text x="{cx + 44:.1f}" y="150" font-family="{FONT_SANS}" font-size="13.5" font-weight="800" fill="#18181b">{esc(lang)}</text>
      <text x="{cx + 44:.1f}" y="165" font-family="{FONT_SANS}" font-size="10.5" fill="#71717a">main language</text>
    </g>
  </g>"""
    return defs, css, body


def scene_matrix(repo: dict[str, Any], card_x: int, card_w: int) -> tuple[str, str, str]:
    """Dark grid-matrix scene spelling the repo name in dot pixels above a clone bar."""
    word = repo["name"].upper()[:8]
    grid_rows = []
    # Compute pixel text layout (5 cols per char + 1 gap)
    pixel_w = sum(len(FONT_5X7.get(ch, FONT_5X7[" "])[0]) for ch in word) + max(0, len(word) - 1)
    total_cols = max(pixel_w + 4, 49)
    total_rows = 11
    step_x = (card_w - 40) / total_cols
    step_y = 9.5
    ox = card_x + 20
    oy = 22
    start_c = (total_cols - pixel_w) // 2
    start_r = 2

    lit_set: set[tuple[int, int]] = set()
    cc = start_c
    for ch in word:
        glyph = FONT_5X7.get(ch, FONT_5X7[" "])
        gw = len(glyph[0])
        for rr in range(7):
            for xx in range(gw):
                if glyph[rr][xx] == "1":
                    lit_set.add((cc + xx, start_r + rr))
        cc += gw + 1

    for r in range(total_rows):
        for c in range(total_cols):
            dx = ox + c * step_x + step_x / 2
            dy = oy + r * step_y + step_y / 2
            if (c, r) in lit_set:
                grid_rows.append(
                    f'<circle class="px" cx="{dx:.1f}" cy="{dy:.1f}" r="2.8" fill="#f8fafc"/>'
                )
            else:
                grid_rows.append(
                    f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="1.5" fill="#1e293b"/>'
                )

    defs = f"""
  <linearGradient id="mtxBg" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#0b1018"/>
    <stop offset="100%" stop-color="#111827"/>
  </linearGradient>
  <linearGradient id="scanGrad" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="#38bdf8" stop-opacity="0"/>
    <stop offset="50%" stop-color="#38bdf8" stop-opacity="0.22"/>
    <stop offset="100%" stop-color="#38bdf8" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="sceneClip">
    <path d="{top_rounded_path(card_x, 8, card_w, 184, 14)}"/>
  </clipPath>"""

    css = """
  .scanner { animation: sweep 4.2s linear infinite; }
  .px { animation: glowPx 3.4s ease-in-out infinite; }
  @keyframes sweep {
    0% { transform: translateX(-140px); }
    100% { transform: translateX(460px); }
  }
  @keyframes glowPx {
    0%, 100% { opacity: 0.88; }
    50% { opacity: 1; }
  }"""

    clone_cmd = f"gh repo clone {repo['full_name']}"
    body = f"""
  <g clip-path="url(#sceneClip)">
    <rect x="{card_x}" y="8" width="{card_w}" height="184" fill="url(#mtxBg)"/>
    {"".join(grid_rows)}
    <rect class="scanner" x="{card_x}" y="8" width="120" height="126" fill="url(#scanGrad)"/>
    <!-- Clone bar -->
    <rect x="{card_x + 20}" y="140" width="{card_w - 40}" height="34" rx="8" fill="#0d1117" stroke="#30363d" stroke-width="1"/>
    <text x="{card_x + 34}" y="161" font-family="{FONT_MONO}" font-size="11.2" font-weight="500" fill="#cbd5e1">{esc(clone_cmd)}</text>
    <rect x="{card_x + card_w - 78}" y="146" width="52" height="22" rx="6" fill="#f8fafc"/>
    <text x="{card_x + card_w - 52}" y="161" text-anchor="middle" font-family="{FONT_SANS}" font-size="10.5" font-weight="700" fill="#0d1117">Clone</text>
  </g>"""
    return defs, css, body


def scene_mindmap(repo: dict[str, Any], card_x: int, card_w: int) -> tuple[str, str, str]:
    """Emerald-green scene displaying a radial mindmap of real repo topics & languages."""
    center_x = card_x + card_w / 2
    center_y = 100.0
    raw_items: list[str] = []
    for k in list((repo.get("languages") or {}).keys())[:4]:
        raw_items.append(k)
    for t in (repo.get("topics") or []):
        if t.lower() not in [x.lower() for x in raw_items]:
            raw_items.append(t)
        if len(raw_items) >= 8:
            break

    # Pre-placed balanced orbit positions around the center node
    offsets = [
        (-136, -54, "#3178C6", "#ffffff"),
        (-152, 8,   "#fef3c7", "#1e293b"),
        (-124, 60,  "#166534", "#dcfce7"),
        (-2,   -64, "#065f46", "#d1fae5"),
        (124,  -54, "#e0f2fe", "#0c4a6e"),
        (146,  6,   "#dcfce7", "#14532d"),
        (120,  60,  "#1e293b", "#f8fafc"),
        (0,    64,  "#fef9c3", "#1e293b"),
    ]

    lines_svg = []
    nodes_svg = []
    for idx, label in enumerate(raw_items[:8]):
        dx, dy, bg, fg = offsets[idx]
        nx, ny = center_x + dx, center_y + dy
        pw = max(56, len(label) * 6.8 + 20)
        lines_svg.append(
            f'<line x1="{center_x:.1f}" y1="{center_y:.1f}" x2="{nx:.1f}" y2="{ny:.1f}" '
            f'stroke="#a7f3d0" stroke-opacity="0.65" stroke-width="1.5" stroke-dasharray="3 3"/>'
        )
        delay = -round(idx * 0.55, 2)
        nodes_svg.append(
            f'<g class="node" style="animation-delay:{delay}s">'
            f'<rect x="{nx - pw / 2:.1f}" y="{ny - 12:.1f}" width="{pw:.1f}" height="24" rx="12" '
            f'fill="{bg}" fill-opacity="0.96"/>'
            f'<text x="{nx:.1f}" y="{ny + 4:.1f}" text-anchor="middle" font-family="{FONT_SANS}" '
            f'font-size="10.8" font-weight="700" fill="{fg}">{esc(label)}</text></g>'
        )

    defs = f"""
  <linearGradient id="emBg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#0a9961"/>
    <stop offset="55%" stop-color="#057a4f"/>
    <stop offset="100%" stop-color="#065f46"/>
  </linearGradient>
  <clipPath id="sceneClip">
    <path d="{top_rounded_path(card_x, 8, card_w, 184, 14)}"/>
  </clipPath>
  <filter id="hubSh" x="-20%" y="-30%" width="140%" height="180%">
    <feDropShadow dx="0" dy="8" stdDeviation="10" flood-color="#022c22" flood-opacity="0.4"/>
  </filter>"""

    css = """
  .node { animation: floatNode 5.4s ease-in-out infinite; }
  @keyframes floatNode {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-3.5px); }
  }"""

    hub_w = max(86, len(repo["name"]) * 11 + 36)
    body = f"""
  <g clip-path="url(#sceneClip)">
    <rect x="{card_x}" y="8" width="{card_w}" height="184" fill="url(#emBg)"/>
    <circle cx="{center_x:.1f}" cy="{center_y:.1f}" r="96" fill="#34d399" fill-opacity="0.14"/>
    {"".join(lines_svg)}
    {"".join(nodes_svg)}
    <g filter="url(#hubSh)">
      <rect x="{center_x - hub_w / 2:.1f}" y="{center_y - 19:.1f}" width="{hub_w:.1f}" height="38" rx="19" fill="#ffffff"/>
      <text x="{center_x:.1f}" y="{center_y + 6:.1f}" text-anchor="middle" font-family="{FONT_SANS}" font-size="16" font-weight="800" fill="#064e3b">{esc(repo['name'])}</text>
    </g>
  </g>"""
    return defs, css, body


def render_grid_card(repo: dict[str, Any], side: str, scene: str, mode: str) -> str:
    p = palette(mode)
    card_x = 8 if side == "left" else 7
    card_w = 435

    if scene == "waveform":
        defs, css, scene_body = scene_waveform(repo, card_x, card_w)
    elif scene == "pills":
        defs, css, scene_body = scene_pills(repo, card_x, card_w)
    elif scene == "matrix":
        defs, css, scene_body = scene_matrix(repo, card_x, card_w)
    else:
        defs, css, scene_body = scene_mindmap(repo, card_x, card_w)

    desc_lines = wrap_text(repo_desc(repo), 56, 2)
    desc_svg = ""
    for i, line in enumerate(desc_lines):
        desc_svg += (
            f'<text x="{card_x + 56}" y="{236 + i * 16}" font-family="{FONT_SANS}" '
            f'font-size="11.8" font-weight="400" fill="{p["muted"]}">{esc(line)}</text>'
        )

    body = f"""
  <rect x="{card_x}" y="8" width="{card_w}" height="262" rx="14" fill="{p['card']}" stroke="{p['border']}" stroke-width="1"/>
  {scene_body}
  <line x1="{card_x}" y1="192" x2="{card_x + card_w}" y2="192" stroke="{p['border']}" stroke-width="1"/>
  {lang_badge_svg(repo.get("language"), card_x + 18, 206, 28, mode)}
  <text x="{card_x + 56}" y="220" font-family="{FONT_SANS}" font-size="15.5" font-weight="800" fill="{p['text']}">{esc(repo['name'])}</text>
  {desc_svg}
"""
    return svg_wrap(450, 274, f"{repo['name']} — {repo_desc(repo)}", css, defs, body)


def render_grid_button(repo: dict[str, Any], side: str, mode: str) -> str:
    p = palette(mode)
    card_x = 8 if side == "left" else 7
    card_w = 435
    stars = repo.get("stargazers_count", 0)

    body = f"""
  <rect x="{card_x}" y="2" width="{card_w}" height="42" rx="11" fill="{p['btn_bg']}" stroke="{p['border']}" stroke-width="1"/>
  <g transform="translate({card_x + 16}, 15) scale(1)">
    <path d="{OCTOCAT_PATH}" fill="{p['gh_fill']}"/>
  </g>
  <text x="{card_x + 40}" y="28" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="{p['text']}">View on GitHub</text>
  {star_icon(card_x + card_w - 46, 16, 13, p['star'])}
  <text x="{card_x + card_w - 18}" y="27.5" text-anchor="end" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="{p['muted']}">{stars}</text>
"""
    return svg_wrap(450, 52, f"View {repo['name']} on GitHub", "", "", body)


def render_row(repo: dict[str, Any], mode: str) -> str:
    p = palette(mode)
    stars = repo.get("stargazers_count", 0)
    right_el = (
        f'{star_icon(844, 29, 13.5, p["star"])}'
        f'<text x="870" y="40.5" text-anchor="end" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="{p["text"]}">{stars}</text>'
        if stars > 0
        else f'<text x="870" y="41" text-anchor="end" font-family="{FONT_SANS}" font-size="15.5" font-weight="500" fill="{p["muted"]}">&#x2197;</text>'
    )
    body = f"""
  <rect x="8" y="4" width="884" height="62" rx="13" fill="{p['card']}" stroke="{p['border']}" stroke-width="1"/>
  {lang_badge_svg(repo.get("language"), 26, 21, 28, mode)}
  <text x="68" y="33" font-family="{FONT_SANS}" font-size="15" font-weight="700" fill="{p['text']}">{esc(repo['name'])}</text>
  <text x="68" y="51" font-family="{FONT_SANS}" font-size="12" font-weight="400" fill="{p['muted']}">{esc(repo['full_name'])}</text>
  {right_el}
"""
    return svg_wrap(900, 70, f"{repo['name']} ({repo['full_name']})", "", "", body)


def render_contact(mode: str) -> str:
    p = palette(mode)
    body = f"""
  <rect x="330" y="16" width="240" height="58" rx="16" fill="{p['pill_bg']}" stroke="{p['border_subtle']}" stroke-width="1"/>
  <g transform="translate(396, 31) scale(1.75)">
    <path d="{OCTOCAT_PATH}" fill="{p['pill_icon']}"/>
  </g>
  <text x="436" y="51.5" font-family="{FONT_SANS}" font-size="19" font-weight="800" fill="{p['pill_text']}">GitHub</text>
"""
    return svg_wrap(900, 88, f"Visit {USERNAME} on GitHub", "", "", body)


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

    return f"""<!-- VarshuDev Portfolio README — auto-generated by scripts/generate_portfolio.py -->
<!-- Adapts automatically to GitHub Light & Dark mode via <picture> sources. -->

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
<a href="https://github.com/{USERNAME}">{pic("contact-github", f"{USERNAME} on GitHub", "100%")}</a>
</p>
"""


# ─── MAIN ──────────────────────────────────────────────────────────────────────
def main() -> None:
    parser = argparse.ArgumentParser(description="Generate animated Portfolio README SVGs.")
    parser.add_argument("--offline", action="store_true", help="Use built-in snapshot without network calls.")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    out_dir = repo_root / "assets" / "portfolio"
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"Generating Portfolio README SVGs for @{USERNAME}...")
    user, repos = load_data(args.offline)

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
        save(f"hero-{mode}.svg", render_hero(user, mode))
        save(f"bar-{mode}.svg", render_bar(user, mode))
        save(f"title-projects-{mode}.svg", render_title("Projects", mode))
        save(f"feature-{FEATURED_REPO}-{mode}.svg", render_feature(repos[FEATURED_REPO], mode))

        for rname, side, scene in grid_specs:
            save(f"card-{rname}-{mode}.svg", render_grid_card(repos[rname], side, scene, mode))
            save(f"btn-{rname}-{mode}.svg", render_grid_button(repos[rname], side, mode))

        save(f"title-more-{mode}.svg", render_title("More projects", mode))
        for rname in MORE_REPOS:
            save(f"row-{rname}-{mode}.svg", render_row(repos[rname], mode))

        save(f"contact-github-{mode}.svg", render_contact(mode))

    readme_path = repo_root / "README.md"
    readme_path.write_text(build_readme(user, repos), encoding="utf-8")

    print(f"[OK] Wrote {written} SVG assets to {out_dir}")
    print(f"[OK] Updated {readme_path}")


if __name__ == "__main__":
    main()
