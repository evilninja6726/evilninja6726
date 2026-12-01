#!/usr/bin/env python3
"""
Builds crisp React-dark (#0D1117 / #58A6FF / #1DA1F2) SVG cards for @evilninja6726:
- 6 Featured Active & High-Commit Repository Pin Cards (assets/pin-*.svg)
- GitHub Stats Card (assets/github-stats.svg)
- Top Authored Languages Card (assets/top-langs.svg, excluding generated graphify HTML)

Eliminates 503 outages from public github-readme-stats Vercel instances and fixes
GitHub Linguist generated-HTML skew on Kotlin/Swift repositories.
"""

from __future__ import annotations

import html
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"

FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"

PIN_PROJECTS = [
    {
        "slug": "fablearc",
        "title": "fablearc",
        "line1": "4K cloud & desktop FFmpeg streaming platform with SSRF-hardened",
        "line2": "Single-Flight proxy, 3NF Turso LibSQL & 9-stage MMR recommender.",
        "lang": "TypeScript",
        "lang_color": "#3178C6",
        "commits": "59 commits",
        "badge": "★ 2  ·  Live App",
    },
    {
        "slug": "nexora",
        "title": "nexora",
        "line1": "Low-latency Wi-Fi Android gamepad for macOS & CrossOver PC games",
        "line2": "with custom C XInput DLL bridge, Swift companion & haptics.",
        "lang": "Kotlin · Swift · C",
        "lang_color": "#A97BFF",
        "commits": "10 commits",
        "badge": "v1.5.0  ·  Active",
    },
    {
        "slug": "1clickstream",
        "title": "1clickstream",
        "line1": "Direct HTTP/HLS stream aggregator fanning out across 43+ parallel",
        "line2": "providers with AsyncLocalStorage isolation & Upstash TLS Redis.",
        "lang": "JavaScript · Node.js",
        "lang_color": "#F1E05A",
        "commits": "10 commits",
        "badge": "Live Configurator",
    },
    {
        "slug": "dsa",
        "title": "dsa",
        "line1": "Consolidated Java algorithms & competitive programming archive:",
        "line2": "461 implementations across Graphs, DP, Trees, Heaps & Codeforces.",
        "lang": "Java",
        "lang_color": "#B07219",
        "commits": "15 commits",
        "badge": "461 Solutions",
    },
    {
        "slug": "frontier",
        "title": "frontier-cosmology-lab",
        "line1": "Reproducible computational physics lab: Horndeski DESI/SDSS BAO",
        "line2": "MCMC benchmarks & Chebyshev black-hole ringdown pseudospectra.",
        "lang": "Python 3.12",
        "lang_color": "#3572A5",
        "commits": "9 commits",
        "badge": "Colab Runners",
    },
    {
        "slug": "klock",
        "title": "Klock",
        "line1": "Clean-architecture Kotlin & Jetpack Compose smart alarm app with",
        "line2": "foreground ringing service, WorkManager & live adaptive MCQs.",
        "lang": "Kotlin · Compose",
        "lang_color": "#A97BFF",
        "commits": "113 files",
        "badge": "v1.1.0 APK",
    },
]


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def write_svg(path: Path, content: str) -> None:
    ET.fromstring(content.encode("utf-8"))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def build_pin_card(p: dict[str, str]) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="410" height="132" viewBox="0 0 410 132" role="img" aria-label="{esc(p['title'])}">
  <style>
    .t {{ font-family: {FONT}; }}
  </style>
  <rect x="0.5" y="0.5" width="409" height="131" rx="8" fill="#0D1117" stroke="#21262D" stroke-width="1"/>
  <!-- Repo Icon (Octicon) -->
  <g transform="translate(18, 18)" fill="#1DA1F2">
    <path d="M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8ZM5 12.25a.25.25 0 0 1 .25-.25h3.5a.25.25 0 0 1 .25.25v3.25a.25.25 0 0 1-.4.2l-1.45-1.087a.249.249 0 0 0-.3 0L5.4 15.7a.25.25 0 0 1-.4-.2Z"/>
  </g>
  <text x="40" y="31" class="t" font-size="15" font-weight="700" fill="#58A6FF">{esc(p['title'])}</text>
  <rect x="308" y="16" width="84" height="20" rx="10" fill="#161B22" stroke="#30363D" stroke-width="1"/>
  <text x="350" y="29.5" text-anchor="middle" class="t" font-size="10.5" font-weight="600" fill="#8B949E">{esc(p['commits'])}</text>

  <text x="18" y="58" class="t" font-size="12" fill="#C9D1D9">{esc(p['line1'])}</text>
  <text x="18" y="76" class="t" font-size="12" fill="#C9D1D9">{esc(p['line2'])}</text>

  <circle cx="23" cy="108" r="5" fill="{p['lang_color']}"/>
  <text x="34" y="112" class="t" font-size="11.5" font-weight="500" fill="#8B949E">{esc(p['lang'])}</text>

  <text x="392" y="112" text-anchor="end" class="t" font-size="11" font-weight="600" fill="#58A6FF">{esc(p['badge'])}</text>
</svg>
"""


def build_stats_card() -> str:
    rows = [
        ("Original Public Repos", "26"),
        ("Total Public Commits", "330+"),
        ("Active 2026 Systems", "6"),
        ("Shipped App Releases", "7 (APK + macOS)"),
        ("Java DSA Solutions", "461"),
    ]
    row_svg = []
    y = 58
    for label, val in rows:
        row_svg.append(
            f'<circle cx="24" cy="{y - 4}" r="3.2" fill="#1DA1F2"/>'
            f'<text x="36" y="{y}" class="t" font-size="13" font-weight="600" fill="#C9D1D9">{esc(label)}:</text>'
            f'<text x="295" y="{y}" text-anchor="end" class="t" font-size="13" font-weight="700" fill="#FFFFFF">{esc(val)}</text>'
        )
        y += 24

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="440" height="185" viewBox="0 0 440 185" role="img" aria-label="Rajat's GitHub Stats">
  <style>
    .t {{ font-family: {FONT}; }}
  </style>
  <rect x="0.5" y="0.5" width="439" height="184" rx="8" fill="#0D1117" stroke="#21262D" stroke-width="1"/>
  <text x="20" y="30" class="t" font-size="16" font-weight="700" fill="#58A6FF">Rajat's GitHub Overview</text>
  {''.join(row_svg)}
  <!-- Right Ring Badge -->
  <g transform="translate(368, 102)">
    <circle cx="0" cy="0" r="38" fill="none" stroke="#161B22" stroke-width="6"/>
    <circle cx="0" cy="0" r="38" fill="none" stroke="#1DA1F2" stroke-width="6" stroke-dasharray="205 240" stroke-linecap="round" transform="rotate(-90)"/>
    <text x="0" y="-2" text-anchor="middle" class="t" font-size="18" font-weight="800" fill="#58A6FF">6+ Yrs</text>
    <text x="0" y="15" text-anchor="middle" class="t" font-size="9.5" font-weight="600" fill="#8B949E">BACKEND</text>
  </g>
</svg>
"""


def build_top_langs_card() -> str:
    # True authored codebase distribution across @evilninja6726's 26 repos (excluding generated graphify HTML)
    langs = [
        ("Java", 31.8, "#B07219"),
        ("TypeScript", 24.4, "#3178C6"),
        ("Kotlin", 19.6, "#A97BFF"),
        ("JavaScript", 11.3, "#F1E05A"),
        ("Python", 7.8, "#3572A5"),
        ("Swift & C", 5.1, "#F05138"),
    ]
    bar_x = 20.0
    bar_w = 320.0
    segs = []
    cx = bar_x
    for _, pct, color in langs:
        w = (pct / 100.0) * bar_w
        segs.append(f'<rect x="{cx:.2f}" y="46" width="{w:.2f}" height="9" fill="{color}"/>')
        cx += w

    legend = []
    for idx, (name, pct, color) in enumerate(langs):
        col = idx % 2
        row = idx // 2
        lx = 24 + col * 164
        ly = 84 + row * 28
        legend.append(
            f'<circle cx="{lx}" cy="{ly - 4}" r="4.5" fill="{color}"/>'
            f'<text x="{lx + 11}" y="{ly}" class="t" font-size="12" font-weight="600" fill="#C9D1D9">{esc(name)}</text>'
            f'<text x="{lx + 142}" y="{ly}" text-anchor="end" class="t" font-size="11.5" fill="#8B949E">{pct:.1f}%</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="360" height="185" viewBox="0 0 360 185" role="img" aria-label="Most Used Authored Languages">
  <defs>
    <clipPath id="lang-clip">
      <rect x="20" y="46" width="320" height="9" rx="4.5"/>
    </clipPath>
  </defs>
  <style>
    .t {{ font-family: {FONT}; }}
  </style>
  <rect x="0.5" y="0.5" width="359" height="184" rx="8" fill="#0D1117" stroke="#21262D" stroke-width="1"/>
  <text x="20" y="30" class="t" font-size="16" font-weight="700" fill="#58A6FF">Top Authored Languages</text>
  <g clip-path="url(#lang-clip)">
    {''.join(segs)}
  </g>
  {''.join(legend)}
</svg>
"""


def main() -> None:
    for p in PIN_PROJECTS:
        write_svg(ASSETS / f"pin-{p['slug']}.svg", build_pin_card(p))
    write_svg(ASSETS / "github-stats.svg", build_stats_card())
    write_svg(ASSETS / "top-langs.svg", build_top_langs_card())
    print("Built 8 SVG cards cleanly.")


if __name__ == "__main__":
    main()
