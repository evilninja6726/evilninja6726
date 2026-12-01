#!/usr/bin/env python3
"""
Generates dark & light Contribution Snake SVGs directly from GitHub's live
/users/<username>/contributions grid (zero third-party API cache delay).
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

USERNAME = "evilninja6726"
DURATION = 22.0
CELL = 11
PITCH = 15

PALETTES = {
    "dark": {
        "empty": "#161b22",
        "levels": ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"],
        "snake": ["#a855f7", "#9333ea", "#7e22ce", "#6b21a8"],
    },
    "light": {
        "empty": "#ebedf0",
        "levels": ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"],
        "snake": ["#8b5cf6", "#7c3aed", "#6d28d9", "#5b21b6"],
    },
}


def fetch_live_github_calendar(username: str) -> dict[dt.date, int]:
    req = urllib.request.Request(
        f"https://github.com/users/{username}/contributions",
        headers={"User-Agent": "Mozilla/5.0"},
    )
    html = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", errors="ignore")
    pairs = re.findall(r'data-date="([^"]+)"[^>]*data-level="([0-4])"', html)
    if not pairs:
        pairs = [(d, l) for l, d in re.findall(r'data-level="([0-4])"[^>]*data-date="([^"]+)"', html)]
    return {dt.date.fromisoformat(d): int(lvl) for d, lvl in pairs}


def step_between(a: tuple[int, int], b: tuple[int, int]) -> list[tuple[int, int]]:
    path = []
    cx, cy = a
    tx, ty = b
    while cx != tx:
        cx += 1 if tx > cx else -1
        path.append((cx, cy))
    while cy != ty:
        cy += 1 if ty > cy else -1
        path.append((cx, cy))
    return path


def build_grid_and_path(by_date: dict[dt.date, int]):
    dates = sorted(by_date.keys())
    first_date, last_date = dates[0], dates[-1]
    start_sunday = first_date - dt.timedelta(days=(first_date.weekday() + 1) % 7)

    cells: dict[tuple[int, int], int] = {}
    max_col = 0
    cur = start_sunday
    while cur <= last_date:
        delta = (cur - start_sunday).days
        col, row = delta // 7, delta % 7
        if first_date <= cur <= last_date:
            cells[(col, row)] = by_date.get(cur, 0)
            max_col = max(max_col, col)
        cur += dt.timedelta(days=1)

    targets = sorted([pos for pos, lvl in cells.items() if lvl > 0], key=lambda p: (p[0], p[1]))
    waypoints = [(-2, 0), (0, 0)]
    if targets:
        rem = list(targets)
        cur_pos = (0, 0)
        while rem:
            nxt = min(rem, key=lambda p: abs(p[0] - cur_pos[0]) + abs(p[1] - cur_pos[1]))
            rem.remove(nxt)
            waypoints.append(nxt)
            cur_pos = nxt
    else:
        waypoints.extend([(0, 3), (max_col, 3)])
    waypoints.extend([(max_col, 6), (max_col + 3, 6)])

    full_path = [waypoints[0]]
    for wp in waypoints[1:]:
        full_path.extend(step_between(full_path[-1], wp))

    eat_step: dict[tuple[int, int], int] = {}
    target_set = set(targets)
    for idx, pos in enumerate(full_path):
        if pos in target_set and pos not in eat_step:
            eat_step[pos] = idx

    return cells, max_col, full_path, eat_step


def render_snake_svg(mode: str, cells, max_col: int, full_path, eat_step) -> str:
    pal = PALETTES[mode]
    n_steps = max(len(full_path) - 1, 1)
    vb_w = (max_col + 1) * PITCH + 32
    vb_h = 7 * PITCH + 44
    css_rules = [f".c{{shape-rendering:geometricPrecision;rx:2px;ry:2px;width:{CELL}px;height:{CELL}px}}"]
    rects = []

    for (c, r), lvl in sorted(cells.items()):
        x, y = c * PITCH, r * PITCH
        color = pal["levels"][min(max(lvl, 0), 4)]
        if (c, r) in eat_step:
            pct = (eat_step[(c, r)] / n_steps) * 100.0
            p_before = max(0.0, pct - 0.15)
            anim_id = f"e_{c}_{r}"
            css_rules.append(
                f"@keyframes {anim_id}{{0%,{p_before:.2f}%{{fill:{color}}}{pct:.2f}%,100%{{fill:{pal['empty']}}}}}"
                f" .{anim_id}{{animation:{anim_id} {DURATION}s linear infinite}}"
            )
            rects.append(f'<rect class="c {anim_id}" x="{x}" y="{y}" fill="{color}"/>')
        else:
            rects.append(f'<rect class="c" x="{x}" y="{y}" fill="{color}"/>')

    bar_y = 7 * PITCH + 14
    ordered_eaten = sorted(eat_step.items(), key=lambda kv: kv[1])
    total_eaten = max(len(ordered_eaten), 1)
    bar_w = (max_col + 1) * PITCH - 4
    seg_w = bar_w / total_eaten
    rects.append(f'<rect x="0" y="{bar_y}" width="{bar_w:.1f}" height="6" rx="3" fill="{pal["empty"]}"/>')
    for i, (pos, step_i) in enumerate(ordered_eaten):
        pct = (step_i / n_steps) * 100.0
        p_before = max(0.0, pct - 0.15)
        color = pal["levels"][min(max(cells[pos], 1), 4)]
        bid = f"b_{i}"
        sx = i * seg_w
        css_rules.append(
            f"@keyframes {bid}{{0%,{p_before:.2f}%{{opacity:0}}{pct:.2f}%,100%{{opacity:1}}}}"
            f" .{bid}{{animation:{bid} {DURATION}s linear infinite}}"
        )
        rects.append(
            f'<rect class="{bid}" x="{sx:.2f}" y="{bar_y}" width="{max(seg_w - 1.0, 2.5):.2f}" height="6" rx="2" fill="{color}"/>'
        )

    snake_elems = []
    for seg_idx, scolor in enumerate(pal["snake"]):
        pts = [
            (s, full_path[max(0, s - seg_idx)][0] * PITCH, full_path[max(0, s - seg_idx)][1] * PITCH)
            for s in range(n_steps + 1)
        ]
        compact = [pts[0]]
        for k in range(1, len(pts) - 1):
            if (pts[k][1] - pts[k - 1][1], pts[k][2] - pts[k - 1][2]) != (
                pts[k + 1][1] - pts[k][1],
                pts[k + 1][2] - pts[k][2],
            ):
                compact.append(pts[k])
        compact.append(pts[-1])
        frames = [f"{(s / n_steps) * 100.0:.2f}%{{transform:translate({sx}px,{sy}px)}}" for s, sx, sy in compact]
        sid = f"snk_{seg_idx}"
        size = CELL + 2 - seg_idx
        off = (CELL - size) / 2.0
        css_rules.append(f"@keyframes {sid}{{{''.join(frames)}}} .{sid}{{animation:{sid} {DURATION}s linear infinite}}")
        snake_elems.append(
            f'<rect class="{sid}" x="{off:.1f}" y="{off:.1f}" width="{size}" height="{size}" rx="3.5" ry="3.5" fill="{scolor}"/>'
        )

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-16 -16 {vb_w} {vb_h}" width="100%">'
        f"<style>{''.join(css_rules)}</style>"
        f"{''.join(rects)}"
        f"{''.join(reversed(snake_elems))}"
        f"</svg>"
    )
    ET.fromstring(svg.encode("utf-8"))
    return svg


def main() -> None:
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/snk_live")
    out_dir.mkdir(parents=True, exist_ok=True)
    by_date = fetch_live_github_calendar(USERNAME)
    cells, max_col, full_path, eat_step = build_grid_and_path(by_date)
    (out_dir / "github-snake-dark.svg").write_text(
        render_snake_svg("dark", cells, max_col, full_path, eat_step), encoding="utf-8"
    )
    (out_dir / "github-snake.svg").write_text(
        render_snake_svg("light", cells, max_col, full_path, eat_step), encoding="utf-8"
    )
    print(f"Generated snake SVGs in {out_dir} | calendar_days={len(by_date)} | green_boxes_eaten={len(eat_step)}")


if __name__ == "__main__":
    main()
