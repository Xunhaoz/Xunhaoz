#!/usr/bin/env python3
"""Render dual-theme interactive Pixel Wild Boar feed bar SVGs.

Zero third-party dependencies (Python 3 stdlib only).
Updates data/boar-stats.json, embeds the exact Pixel Wild Boar from
assets/pixel-boar.svg, renders dark & light SVGs, and optionally bumps
?v=<total> inside <!-- BOAR_FEED_START --> ... <!-- BOAR_FEED_END --> in README.md.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

EXIT_OK = 0
EXIT_ERROR = 1
EXIT_INVALID_ACTOR = 2
EXIT_COOLDOWN = 3

ACTOR_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")
BOAR_FEED_START = "<!-- BOAR_FEED_START -->"
BOAR_FEED_END = "<!-- BOAR_FEED_END -->"
VERSION_RE = re.compile(r"(boar-feed-(?:dark|light)\.svg)(?:\?v=\d+)?")

TREATS_PER_LEVEL = 5
MAX_RECENT_FEEDERS_STORED = 10
TIMESTAMP_RETENTION_HOURS = 48

FONT_SANS = (
    "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans TC', "
    "'PingFang TC', Helvetica, Arial, sans-serif"
)
FONT_MONO = (
    "'SF Mono', 'JetBrains Mono', ui-monospace, Menlo, Consolas, monospace"
)

THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "prefix": "bf-d",
        "bg_start": "#1a1a2e",
        "bg_end": "#141d33",
        "border": "#2a3654",
        "glow_color": "#00c896",
        "glow_opacity": "0.10",
        "stage_bg": "#11182c",
        "stage_border": "#263556",
        "title": "#f8fafc",
        "subtitle": "#94a3b8",
        "muted": "#8b9bb4",
        "muted_soft": "#7486a3",
        "count": "#f8fafc",
        "divider": "#2c3b5e",
        "pill_bg": "#112c33",
        "pill_border": "#1e5454",
        "pill_dot": "#00c896",
        "pill_text": "#6ee7b7",
        "track_bg": "#0f172a",
        "track_border": "#243456",
        "prog_start": "#0070f3",
        "prog_mid": "#00a2c7",
        "prog_end": "#00c896",
        "friends_accent": "#7dd3fc",
        "potato_fill": "#f59e0b",
        "potato_stroke": "#fbbf24",
        "potato_highlight": "#fef3c7",
        "coffee_fill": "#1e3a5f",
        "coffee_stroke": "#60a5fa",
        "coffee_steam": "#00c896",
    },
    "light": {
        "prefix": "bf-l",
        "bg_start": "#f8f9fa",
        "bg_end": "#f8f9fa",
        "border": "#dde4ee",
        "glow_color": "#0070f3",
        "glow_opacity": "0.05",
        "stage_bg": "#ffffff",
        "stage_border": "#d8e2ef",
        "title": "#1f2937",
        "subtitle": "#52606d",
        "muted": "#52606d",
        "muted_soft": "#64748b",
        "count": "#111827",
        "divider": "#d5dfec",
        "pill_bg": "#ecfdf5",
        "pill_border": "#a7f3d0",
        "pill_dot": "#00a87e",
        "pill_text": "#047857",
        "track_bg": "#e6edf6",
        "track_border": "#d2ddeb",
        "prog_start": "#0070f3",
        "prog_mid": "#0099be",
        "prog_end": "#00c896",
        "friends_accent": "#005cc5",
        "potato_fill": "#ea580c",
        "potato_stroke": "#c2410c",
        "potato_highlight": "#ffedd5",
        "coffee_fill": "#e8f2ff",
        "coffee_stroke": "#0070f3",
        "coffee_steam": "#00a87e",
    },
}


def compute_level_and_mood(total: int) -> tuple[int, int, str]:
    """Return (level, progress_in_level, mood_label) for total treats."""
    safe_total = max(0, int(total))
    level = (safe_total // TREATS_PER_LEVEL) + 1
    progress = safe_total % TREATS_PER_LEVEL
    if safe_total == 0:
        mood = "Ready for Snacks"
    elif level == 1:
        mood = "Happy Munching"
    elif level == 2:
        mood = "Caffeinated Boar"
    elif level == 3:
        mood = "Cozy & Full"
    elif level == 4:
        mood = "Debugging Buddy"
    else:
        mood = "DianShen Mode"
    return level, progress, mood


def validate_actor(actor: str) -> str:
    """Strictly validate GitHub username format."""
    if not actor or not ACTOR_RE.match(actor):
        raise ValueError(
            f"Invalid GitHub username: {actor!r}. "
            "Must match ^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$"
        )
    return actor


def load_stats(path: Path) -> dict[str, Any]:
    """Load and normalize boar stats JSON."""
    if not path.exists():
        return {
            "feeds": 0,
            "coffees": 0,
            "total": 0,
            "recent_feeders": [],
            "recent_timestamps": {},
            "last_updated": None,
        }

    with path.open("r", encoding="utf-8") as fh:
        raw = json.load(fh)

    feeds = max(0, int(raw.get("feeds", 0)))
    coffees = max(0, int(raw.get("coffees", 0)))
    total = feeds + coffees

    recent_feeders: list[str] = []
    for item in raw.get("recent_feeders", []):
        if isinstance(item, str) and ACTOR_RE.match(item):
            if item.lower() not in {x.lower() for x in recent_feeders}:
                recent_feeders.append(item)

    recent_timestamps: dict[str, str] = {}
    raw_ts = raw.get("recent_timestamps", {})
    if isinstance(raw_ts, dict):
        for k, v in raw_ts.items():
            if isinstance(k, str) and isinstance(v, str) and ACTOR_RE.match(k):
                recent_timestamps[k.lower()] = v

    return {
        "feeds": feeds,
        "coffees": coffees,
        "total": total,
        "recent_feeders": recent_feeders[:MAX_RECENT_FEEDERS_STORED],
        "recent_timestamps": recent_timestamps,
        "last_updated": raw.get("last_updated"),
    }


def save_stats(path: Path, stats: dict[str, Any]) -> None:
    """Atomically write formatted JSON stats file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    content = json.dumps(stats, indent=2, ensure_ascii=False) + "\n"
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    tmp_path.write_text(content, encoding="utf-8")
    tmp_path.replace(path)


def parse_iso_utc(value: str) -> dt.datetime | None:
    """Parse ISO-8601 UTC timestamp safely."""
    try:
        normalized = value.replace("Z", "+00:00")
        parsed = dt.datetime.fromisoformat(normalized)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt.timezone.utc)
        return parsed.astimezone(dt.timezone.utc)
    except ValueError:
        return None


def prune_timestamps(
    timestamps: dict[str, str], now: dt.datetime
) -> dict[str, str]:
    """Drop stale per-user timestamps older than TIMESTAMP_RETENTION_HOURS."""
    cutoff = now - dt.timedelta(hours=TIMESTAMP_RETENTION_HOURS)
    kept: dict[str, str] = {}
    for user_key, ts_str in timestamps.items():
        parsed = parse_iso_utc(ts_str)
        if parsed is not None and parsed >= cutoff:
            kept[user_key] = ts_str
    return kept


def load_pixel_boar_rects(boar_svg_path: Path) -> list[tuple[str, list[dict[str, str]]]]:
    """Read exact pixel <rect> layers from assets/pixel-boar.svg."""
    if not boar_svg_path.exists():
        raise FileNotFoundError(
            f"Canonical pixel boar SVG not found at {boar_svg_path}"
        )

    tree = ET.parse(boar_svg_path)
    root = tree.getroot()

    def strip_ns(tag: str) -> str:
        return tag.split("}", 1)[-1] if "}" in tag else tag

    boar_group = None
    for elem in root.iter():
        if strip_ns(elem.tag) == "g" and elem.attrib.get("id") == "pb-boar":
            boar_group = elem
            break

    if boar_group is None:
        raise ValueError(f"Missing <g id='pb-boar'> in {boar_svg_path}")

    layers: list[tuple[str, list[dict[str, str]]]] = []
    for child in boar_group:
        if strip_ns(child.tag) == "g":
            layer_id = child.attrib.get("id", "layer")
            rects = []
            for r in child:
                if strip_ns(r.tag) == "rect":
                    rects.append(
                        {
                            "x": r.attrib["x"],
                            "y": r.attrib["y"],
                            "width": r.attrib["width"],
                            "height": r.attrib["height"],
                            "fill": r.attrib["fill"],
                        }
                    )
            if rects:
                layers.append((layer_id, rects))

    if not layers:
        raise ValueError(f"No pixel rects found inside pb-boar in {boar_svg_path}")
    return layers


def format_friends_text(recent_feeders: list[str], max_chars: int = 30) -> str:
    """Format up to 3 latest validated feeders without overflowing card width."""
    if not recent_feeders:
        return ""

    chosen: list[str] = []
    for user in recent_feeders[:3]:
        tag = f"@{user}"
        candidate = ", ".join(chosen + [tag])
        if len(candidate) <= max_chars:
            chosen.append(tag)
        elif not chosen:
            chosen.append(tag[: max_chars - 3] + "...")
            break
        else:
            break
    return ", ".join(chosen)


def render_svg(
    theme_name: str,
    stats: dict[str, Any],
    boar_layers: list[tuple[str, list[dict[str, str]]]],
) -> str:
    """Build crisp self-contained SVG markup for dark or light theme."""
    t = THEMES[theme_name]
    p = t["prefix"]

    feeds = int(stats["feeds"])
    coffees = int(stats["coffees"])
    total = int(stats["total"])
    recent_feeders: list[str] = list(stats.get("recent_feeders", []))

    level, progress, mood = compute_level_and_mood(total)
    next_level = level + 1

    pill_text = f"Lv.{level} · {mood}"
    pill_text_esc = html.escape(pill_text, quote=True)
    # Balanced width for 11.5px sans-serif + status dot + symmetrical padding
    pill_w = max(146, int(round(len(pill_text) * 6.05 + 34)))
    pill_x = 816 - pill_w
    pill_dot_cx = pill_x + 12.5
    pill_text_x = pill_x + 22.0

    # Segmented progress bar: 5 crisp rounded slots across x=110..716 (606px)
    bar_x = 110.0
    bar_y = 54.0
    bar_w = 606.0
    bar_h = 10.0
    seg_gap = 6.0
    seg_w = (bar_w - seg_gap * (TREATS_PER_LEVEL - 1)) / TREATS_PER_LEVEL

    segment_lines: list[str] = []
    for idx in range(TREATS_PER_LEVEL):
        sx = bar_x + idx * (seg_w + seg_gap)
        if idx < progress:
            segment_lines.append(
                f'    <rect x="{sx:.1f}" y="{bar_y:.1f}" width="{seg_w:.1f}" '
                f'height="{bar_h:.1f}" rx="5" fill="url(#{p}-prog)"/>'
            )
        else:
            segment_lines.append(
                f'    <rect x="{sx:.1f}" y="{bar_y:.1f}" width="{seg_w:.1f}" '
                f'height="{bar_h:.1f}" rx="5" fill="{t["track_bg"]}" '
                f'stroke="{t["track_border"]}" stroke-width="1"/>'
            )

    progress_label_esc = html.escape(
        f"{progress} / {TREATS_PER_LEVEL} to Lv.{next_level}", quote=True
    )

    # Dynamic Row 3 layout so counts of any digit length stay evenly spaced
    feeds_str = str(feeds)
    coffees_str = str(coffees)
    div1_x = max(296, int(132 + 140 + len(feeds_str) * 7.5 + 16))
    coffee_icon_x = div1_x + 16
    coffee_text_x = coffee_icon_x + 22
    div2_x = max(456, int(coffee_text_x + 98 + len(coffees_str) * 7.5 + 16))
    friends_x = div2_x + 16

    friends_raw = format_friends_text(recent_feeders, max_chars=28)
    if friends_raw:
        friends_esc = html.escape(friends_raw, quote=True)
        friends_markup = (
            f'<text x="{friends_x}" y="89.5" font-family="{FONT_SANS}" '
            f'font-size="12" font-weight="400" fill="{t["muted"]}">'
            f'Latest friends: <tspan font-weight="600" '
            f'fill="{t["friends_accent"]}">{friends_esc}</tspan></text>'
        )
    else:
        friends_markup = (
            f'<text x="{friends_x}" y="89.5" font-family="{FONT_SANS}" '
            f'font-size="12" font-weight="400" fill="{t["muted_soft"]}">'
            f"Be the first to feed the boar via Issue!</text>"
        )

    # Render exact pixel wild boar scaled 0.25x (2x2 crisp integer pixels)
    # centered inside the 72x72 medallion at x=20..92, y=22..94
    boar_svg_lines: list[str] = []
    for layer_id, rects in boar_layers:
        safe_layer = html.escape(f"{p}-{layer_id}", quote=True)
        boar_svg_lines.append(f'    <g id="{safe_layer}">')
        for r in rects:
            boar_svg_lines.append(
                f'      <rect x="{html.escape(r["x"], quote=True)}" '
                f'y="{html.escape(r["y"], quote=True)}" '
                f'width="{html.escape(r["width"], quote=True)}" '
                f'height="{html.escape(r["height"], quote=True)}" '
                f'fill="{html.escape(r["fill"], quote=True)}"/>'
            )
        boar_svg_lines.append("    </g>")

    aria_label = html.escape(
        f"Pixel Boar Lounge — {pill_text}, Sweet Potatoes: {feeds}, "
        f"Coffees: {coffees}",
        quote=True,
    )

    bg_def = (
        f'    <linearGradient id="{p}-bg" x1="0%" y1="0%" x2="100%" y2="100%">\n'
        f'      <stop offset="0%" stop-color="{t["bg_start"]}"/>\n'
        f'      <stop offset="100%" stop-color="{t["bg_end"]}"/>\n'
        f"    </linearGradient>"
    )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="112" viewBox="0 0 840 112" role="img" aria-label="{aria_label}">
  <title>Pixel Boar Lounge · 投餵進度</title>
  <defs>
{bg_def}
    <linearGradient id="{p}-accent" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0070f3"/>
      <stop offset="100%" stop-color="#00c896"/>
    </linearGradient>
    <linearGradient id="{p}-prog" gradientUnits="userSpaceOnUse" x1="110" y1="0" x2="716" y2="0">
      <stop offset="0%" stop-color="{t["prog_start"]}"/>
      <stop offset="55%" stop-color="{t["prog_mid"]}"/>
      <stop offset="100%" stop-color="{t["prog_end"]}"/>
    </linearGradient>
    <radialGradient id="{p}-glow" cx="7%" cy="50%" r="36%">
      <stop offset="0%" stop-color="{t["glow_color"]}" stop-opacity="{t["glow_opacity"]}"/>
      <stop offset="100%" stop-color="{t["glow_color"]}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="{p}-clip">
      <rect x="0.5" y="0.5" width="839" height="111" rx="12" ry="12"/>
    </clipPath>
    <clipPath id="{p}-topclip">
      <rect x="0" y="0" width="840" height="112" rx="12.5" ry="12.5"/>
    </clipPath>
  </defs>

  <!-- Card Surface -->
  <g clip-path="url(#{p}-clip)">
    <rect x="0.5" y="0.5" width="839" height="111" fill="url(#{p}-bg)"/>
    <rect x="0.5" y="0.5" width="839" height="111" fill="url(#{p}-glow)"/>
  </g>

  <!-- Card Border -->
  <rect x="0.5" y="0.5" width="839" height="111" rx="12" ry="12" fill="none" stroke="{t["border"]}" stroke-width="1"/>

  <!-- Top Gradient Accent Bar -->
  <g clip-path="url(#{p}-topclip)">
    <rect x="0" y="0" width="840" height="3.5" fill="url(#{p}-accent)"/>
  </g>

  <!-- Left 72x72 Pixel Wild Boar Medallion (exact pixel-boar.svg, zero lightning) -->
  <rect x="20" y="22" width="72" height="72" rx="12" fill="{t["stage_bg"]}" stroke="{t["stage_border"]}" stroke-width="1"/>
  <g id="{p}-boar" transform="translate(24, 26) scale(0.25)" shape-rendering="crispEdges">
{chr(10).join(boar_svg_lines)}
  </g>

  <!-- Row 1: Title & Level/Mood Pill -->
  <text x="110" y="38" font-family="{FONT_SANS}" font-size="15.5" font-weight="700" letter-spacing="-0.15" fill="{t["title"]}">Pixel Boar Lounge <tspan font-weight="500" fill="{t["subtitle"]}">· 投餵進度</tspan></text>

  <g id="{p}-level-pill">
    <rect x="{pill_x}" y="22" width="{pill_w}" height="22" rx="11" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="1"/>
    <circle cx="{pill_dot_cx}" cy="33" r="3.2" fill="{t["pill_dot"]}"/>
    <text x="{pill_text_x}" y="36.8" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="{t["pill_text"]}">{pill_text_esc}</text>
  </g>

  <!-- Row 2: Segmented Progress Bar (5 treats per level) -->
  <g id="{p}-progress">
{chr(10).join(segment_lines)}
  </g>
  <text x="816" y="63" text-anchor="end" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" fill="{t["subtitle"]}">{progress_label_esc}</text>

  <!-- Row 3: Minimal Vector Icons, Counters & Latest Friends -->
  <g id="{p}-stats">
    <!-- Sweet Potato Vector Icon -->
    <g transform="translate(110, 77)">
      <path d="M1.4 13.0 C1.9 9.5 3.8 5.9 6.7 3.8 C9.4 1.9 12.2 1.7 14.5 2.4 C13.9 5.5 12.1 9.0 9.1 11.2 C6.5 13.1 3.7 13.5 1.4 13.0 Z" fill="{t["potato_fill"]}" stroke="{t["potato_stroke"]}" stroke-width="1.15" stroke-linejoin="round"/>
      <path d="M4.6 10.6 C6.5 9.1 8.8 7.2 11.1 5.0" fill="none" stroke="{t["potato_highlight"]}" stroke-width="1.25" stroke-linecap="round" opacity="0.9"/>
      <circle cx="5.2" cy="7.5" r="0.65" fill="{t["potato_highlight"]}" opacity="0.8"/>
      <circle cx="9.8" cy="8.7" r="0.65" fill="{t["potato_highlight"]}" opacity="0.8"/>
    </g>
    <text x="132" y="89.5" font-family="{FONT_SANS}" font-size="12" font-weight="400" fill="{t["muted"]}">Sweet Potatoes (地瓜): <tspan font-family="{FONT_MONO}" font-weight="700" fill="{t["count"]}">{html.escape(feeds_str, quote=True)}</tspan></text>

    <line x1="{div1_x}" y1="79" x2="{div1_x}" y2="92" stroke="{t["divider"]}" stroke-width="1"/>

    <!-- Coffee Cup Vector Icon -->
    <g transform="translate({coffee_icon_x}, 77)">
      <path d="M2.4 6.4 H11.2 V10.8 C11.2 12.7 9.7 14.1 7.8 14.1 H5.8 C3.9 14.1 2.4 12.7 2.4 10.8 Z" fill="{t["coffee_fill"]}" stroke="{t["coffee_stroke"]}" stroke-width="1.3" stroke-linejoin="round"/>
      <path d="M11.2 7.5 H12.6 C13.7 7.5 14.5 8.3 14.5 9.4 C14.5 10.5 13.7 11.3 12.6 11.3 H11.2" fill="none" stroke="{t["coffee_stroke"]}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M5.2 4.5 C5.2 3.4 6.1 3.1 6.1 2.0 M8.3 4.5 C8.3 3.4 9.2 3.1 9.2 2.0" fill="none" stroke="{t["coffee_steam"]}" stroke-width="1.25" stroke-linecap="round"/>
    </g>
    <text x="{coffee_text_x}" y="89.5" font-family="{FONT_SANS}" font-size="12" font-weight="400" fill="{t["muted"]}">Coffees (咖啡): <tspan font-family="{FONT_MONO}" font-weight="700" fill="{t["count"]}">{html.escape(coffees_str, quote=True)}</tspan></text>

    <line x1="{div2_x}" y1="79" x2="{div2_x}" y2="92" stroke="{t["divider"]}" stroke-width="1"/>

    {friends_markup}
  </g>
</svg>
"""
    return svg


def update_readme_cache_buster(readme_path: Path, total: int) -> bool:
    """Update only ?v=<total> inside BOAR_FEED_START..BOAR_FEED_END markers."""
    if not readme_path.exists():
        print(
            f"Warning: README file not found at {readme_path}; skipping update.",
            file=sys.stderr,
        )
        return False

    original = readme_path.read_text(encoding="utf-8")
    start_idx = original.find(BOAR_FEED_START)
    end_idx = original.find(BOAR_FEED_END)

    if start_idx == -1 or end_idx == -1 or end_idx <= start_idx:
        print(
            f"Warning: Markers {BOAR_FEED_START} / {BOAR_FEED_END} not found "
            f"in {readme_path}; leaving README unchanged.",
            file=sys.stderr,
        )
        return False

    section_start = start_idx + len(BOAR_FEED_START)
    before = original[:section_start]
    middle = original[section_start:end_idx]
    after = original[end_idx:]

    updated_middle = VERSION_RE.sub(rf"\1?v={total}", middle)
    if updated_middle == middle:
        return False

    updated_full = before + updated_middle + after
    tmp_path = readme_path.with_suffix(readme_path.suffix + ".tmp")
    tmp_path.write_text(updated_full, encoding="utf-8")
    tmp_path.replace(readme_path)
    return True


def write_github_outputs(values: dict[str, Any]) -> None:
    """Append key=value pairs to $GITHUB_OUTPUT if set."""
    output_file = os.environ.get("GITHUB_OUTPUT")
    if not output_file:
        return
    with open(output_file, "a", encoding="utf-8") as fh:
        for key, val in values.items():
            clean = str(val).replace("\r", " ").replace("\n", " ")
            fh.write(f"{key}={clean}\n")


def parse_args(argv: list[str]) -> argparse.Namespace:
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Update boar feed stats and render dual-theme SVGs."
    )
    parser.add_argument(
        "--data",
        type=Path,
        default=Path("data/boar-stats.json"),
        help="Path to boar-stats.json",
    )
    parser.add_argument(
        "--out-dark",
        type=Path,
        default=Path("assets/boar-feed-dark.svg"),
        help="Output path for dark theme SVG",
    )
    parser.add_argument(
        "--out-light",
        type=Path,
        default=Path("assets/boar-feed-light.svg"),
        help="Output path for light theme SVG",
    )
    parser.add_argument(
        "--boar-svg",
        type=Path,
        default=repo_root / "assets" / "pixel-boar.svg",
        help="Path to canonical pixel-boar.svg mascot",
    )
    parser.add_argument(
        "--readme",
        type=Path,
        default=None,
        help="Optional path to README.md to update ?v=<total> inside markers",
    )
    parser.add_argument(
        "--action",
        choices=("feed", "coffee", "render"),
        default="render",
        help="Action to perform",
    )
    parser.add_argument(
        "--actor",
        type=str,
        default="",
        help="GitHub username triggering feed/coffee",
    )
    parser.add_argument(
        "--cooldown-minutes",
        type=int,
        default=10,
        help="Per-user cooldown in minutes (default: 10)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Bypass per-user cooldown check",
    )
    parser.add_argument(
        "--write-github-output",
        action="store_true",
        help="Write result metadata to $GITHUB_OUTPUT when present",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    now = dt.datetime.now(dt.timezone.utc)
    now_iso = now.replace(microsecond=0).isoformat().replace("+00:00", "Z")

    stats = load_stats(args.data)
    actor = ""

    if args.action in ("feed", "coffee"):
        try:
            actor = validate_actor(args.actor)
        except ValueError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            if args.write_github_output:
                write_github_outputs(
                    {"status": "invalid_actor", "action": args.action}
                )
            return EXIT_INVALID_ACTOR

        stats["recent_timestamps"] = prune_timestamps(
            stats["recent_timestamps"], now
        )
        actor_key = actor.lower()

        if not args.force and args.cooldown_minutes > 0:
            last_ts_str = stats["recent_timestamps"].get(actor_key)
            if last_ts_str:
                last_dt = parse_iso_utc(last_ts_str)
                if last_dt is not None:
                    cooldown_secs = args.cooldown_minutes * 60
                    elapsed = (now - last_dt).total_seconds()
                    if elapsed < cooldown_secs:
                        remaining_min = max(
                            1, math.ceil((cooldown_secs - elapsed) / 60.0)
                        )
                        level, _, mood = compute_level_and_mood(stats["total"])
                        print(
                            f"Cooldown active for @{actor}: please wait "
                            f"~{remaining_min} min before feeding again.",
                            file=sys.stderr,
                        )
                        if args.write_github_output:
                            write_github_outputs(
                                {
                                    "status": "cooldown",
                                    "action": args.action,
                                    "actor": actor,
                                    "cooldown_remaining": remaining_min,
                                    "level": level,
                                    "mood": mood,
                                    "feeds": stats["feeds"],
                                    "coffees": stats["coffees"],
                                    "total": stats["total"],
                                }
                            )
                        return EXIT_COOLDOWN

        if args.action == "feed":
            stats["feeds"] += 1
        else:
            stats["coffees"] += 1
        stats["total"] = stats["feeds"] + stats["coffees"]

        # Place actor at front of recent_feeders (deduped case-insensitively)
        existing = [
            u for u in stats["recent_feeders"] if u.lower() != actor_key
        ]
        stats["recent_feeders"] = ([actor] + existing)[
            :MAX_RECENT_FEEDERS_STORED
        ]
        stats["recent_timestamps"][actor_key] = now_iso
        stats["last_updated"] = now_iso
        save_stats(args.data, stats)
    elif args.actor:
        # Validate even on render if explicitly supplied
        try:
            actor = validate_actor(args.actor)
        except ValueError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return EXIT_INVALID_ACTOR

    boar_layers = load_pixel_boar_rects(args.boar_svg)

    dark_svg = render_svg("dark", stats, boar_layers)
    light_svg = render_svg("light", stats, boar_layers)

    # Self-verify generated XML before writing
    ET.fromstring(dark_svg)
    ET.fromstring(light_svg)

    args.out_dark.parent.mkdir(parents=True, exist_ok=True)
    args.out_light.parent.mkdir(parents=True, exist_ok=True)
    args.out_dark.write_text(dark_svg, encoding="utf-8")
    args.out_light.write_text(light_svg, encoding="utf-8")

    readme_updated = False
    if args.readme is not None:
        readme_updated = update_readme_cache_buster(args.readme, stats["total"])

    level, progress, mood = compute_level_and_mood(stats["total"])
    if args.write_github_output:
        write_github_outputs(
            {
                "status": "accepted",
                "action": args.action,
                "actor": actor,
                "level": level,
                "progress": progress,
                "mood": mood,
                "feeds": stats["feeds"],
                "coffees": stats["coffees"],
                "total": stats["total"],
                "readme_updated": str(readme_updated).lower(),
            }
        )

    print(
        f"Rendered boar feed SVGs (action={args.action}, total={stats['total']}, "
        f"feeds={stats['feeds']}, coffees={stats['coffees']}, "
        f"level=Lv.{level} · {mood})"
    )
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
