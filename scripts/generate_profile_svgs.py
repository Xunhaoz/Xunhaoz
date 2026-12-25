#!/usr/bin/env python3
"""Generate frameless, minimalist dual-theme SVG assets for Xunhaoz's GitHub Profile.

Generates:
  - assets/hero-light.svg
  - assets/hero-dark.svg
  - assets/interests-light.svg
  - assets/interests-dark.svg

Zero third-party dependencies (Python 3 stdlib only).
Embeds the canonical Pixel Wild Boar from assets/pixel-boar.svg.
"""

from __future__ import annotations

import html
import math
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
BOAR_SVG = ASSETS / "pixel-boar.svg"

FONT_SANS = (
    "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans TC', "
    "'PingFang TC', Helvetica, Arial, sans-serif"
)
FONT_MONO = (
    "'SF Mono', 'JetBrains Mono', ui-monospace, Menlo, Consolas, "
    "'Noto Sans TC', monospace"
)

THEMES: dict[str, dict[str, str]] = {
    "light": {
        "prefix": "l",
        "ink": "#111827",
        "ink_secondary": "#334155",
        "ink_muted": "#64748b",
        "ink_faint": "#94a3b8",
        "hairline": "#cbd5e1",
        "hairline_soft": "#e2e8f0",
        "cobalt": "#0066e0",
        "cobalt_soft": "#3b82f6",
        "teal": "#009975",
        "teal_soft": "#14b8a6",
        "violet": "#5b5ce6",
        "violet_soft": "#818cf8",
        "amber": "#c77800",
        "boar_glow": "#0066e0",
        "boar_glow_opacity": "0.08",
        "shadow": "#475569",
        "node_fill": "#ffffff",
        "fan_outer_opacity": "0.09",
        "fan_inner_opacity": "0.17",
        "grid_opacity": "0.45",
        "edge_opacity": "0.24",
    },
    "dark": {
        "prefix": "d",
        "ink": "#f1f5f9",
        "ink_secondary": "#cbd5e1",
        "ink_muted": "#8b9bb4",
        "ink_faint": "#64748b",
        "hairline": "#2b374b",
        "hairline_soft": "#1e293b",
        "cobalt": "#60a5fa",
        "cobalt_soft": "#93c5fd",
        "teal": "#2dd4bf",
        "teal_soft": "#5eead4",
        "violet": "#a5b4fc",
        "violet_soft": "#c7d2fe",
        "amber": "#fbbf24",
        "boar_glow": "#2dd4bf",
        "boar_glow_opacity": "0.11",
        "shadow": "#020617",
        "node_fill": "#0d1117",
        "fan_outer_opacity": "0.12",
        "fan_inner_opacity": "0.22",
        "grid_opacity": "0.40",
        "edge_opacity": "0.24",
    },
}


def load_pixel_boar_layers(boar_svg_path: Path) -> list[tuple[str, list[dict[str, str]]]]:
    """Read exact pixel <rect> layers from assets/pixel-boar.svg."""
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
            rects = [
                {
                    "x": r.attrib["x"],
                    "y": r.attrib["y"],
                    "width": r.attrib["width"],
                    "height": r.attrib["height"],
                    "fill": r.attrib["fill"],
                }
                for r in child
                if strip_ns(r.tag) == "rect"
            ]
            if rects:
                layers.append((layer_id, rects))
    return layers


def render_boar_markup(
    layers: list[tuple[str, list[dict[str, str]]]], id_prefix: str
) -> str:
    lines: list[str] = []
    for layer_id, rects in layers:
        safe_id = html.escape(f"{id_prefix}-{layer_id}", quote=True)
        lines.append(f'          <g id="{safe_id}">')
        for r in rects:
            lines.append(
                f'            <rect x="{r["x"]}" y="{r["y"]}" '
                f'width="{r["width"]}" height="{r["height"]}" fill="{r["fill"]}"/>'
            )
        lines.append("          </g>")
    return "\n".join(lines)


def render_hero(theme_name: str, boar_layers: list[tuple[str, list[dict[str, str]]]]) -> str:
    """Render frameless, transparent-canvas minimalist Hero SVG (840 x 172)."""
    t = THEMES[theme_name]
    p = f"hr-{t['prefix']}"
    boar_markup = render_boar_markup(boar_layers, p)

    # Subtle decorative harmonic wave in top-right (open-canvas minimal signature)
    wave_pts_1 = []
    wave_pts_2 = []
    for i in range(0, 49):
        x = 678 + i * 3.0
        phase = i / 48.0 * 2.0 * math.pi
        y1 = 36.0 + math.sin(phase * 1.5) * 7.0 * math.sin(i / 48.0 * math.pi)
        y2 = 36.0 + math.cos(phase * 1.5 + 0.7) * 5.0 * math.sin(i / 48.0 * math.pi)
        wave_pts_1.append(f"{x:.1f},{y1:.1f}")
        wave_pts_2.append(f"{x:.1f},{y2:.1f}")
    wave_path_1 = "M " + " L ".join(wave_pts_1)
    wave_path_2 = "M " + " L ".join(wave_pts_2)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 172" width="840" height="172" role="img" aria-labelledby="{p}-title {p}-desc">
  <title id="{p}-title">Xunhaoz · 張勛皓 — Systems, ML &amp; DL, Quantitative Finance &amp; Econometrics, Quantum Computing</title>
  <desc id="{p}-desc">Minimalist frameless GitHub profile hero with the Pixel Wild Boar mascot and domain overview.</desc>
  <defs>
    <radialGradient id="{p}-boar-glow" cx="102" cy="84" r="76" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['boar_glow']}" stop-opacity="{t['boar_glow_opacity']}"/>
      <stop offset="100%" stop-color="{t['boar_glow']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="{p}-rule" x1="16" y1="0" x2="824" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['hairline']}" stop-opacity="0"/>
      <stop offset="8%" stop-color="{t['hairline']}" stop-opacity="1"/>
      <stop offset="92%" stop-color="{t['hairline']}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t['hairline']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="{p}-wave-grad" x1="678" y1="0" x2="822" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['cobalt']}" stop-opacity="0"/>
      <stop offset="30%" stop-color="{t['cobalt']}" stop-opacity="0.55"/>
      <stop offset="70%" stop-color="{t['teal']}" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="{t['violet']}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
    .eyebrow {{
      font-family: {FONT_MONO};
      font-size: 10.5px;
      font-weight: 600;
      letter-spacing: 1.6px;
    }}
    .name-en {{
      font-family: {FONT_SANS};
      font-size: 34px;
      font-weight: 700;
      letter-spacing: -0.7px;
    }}
    .name-zh {{
      font-family: {FONT_SANS};
      font-size: 26px;
      font-weight: 500;
      letter-spacing: 0.4px;
    }}
    .domain-line {{
      font-family: {FONT_SANS};
      font-size: 13.5px;
      font-weight: 400;
      letter-spacing: 0.1px;
    }}
    .mono-note {{
      font-family: {FONT_MONO};
      font-size: 11.5px;
      font-weight: 400;
    }}
    .boar-float {{
      animation: {p}Float 3.8s ease-in-out -0.8s infinite;
    }}
    .boar-shadow {{
      transform-box: fill-box;
      transform-origin: center;
      animation: {p}Shadow 3.8s ease-in-out -0.8s infinite;
    }}
    .boar-blink {{
      opacity: 0;
      animation: {p}Blink 5.4s linear infinite;
    }}
    .cursor-blink {{
      animation: {p}Cursor 1.1s steps(1, end) infinite;
    }}
    .dot-pulse {{
      animation: {p}Pulse 2.8s ease-in-out infinite;
    }}
    @keyframes {p}Float {{
      0%, 100% {{ transform: translateY(2.5px); }}
      50% {{ transform: translateY(-2.5px); }}
    }}
    @keyframes {p}Shadow {{
      0%, 100% {{ transform: scaleX(1.03); opacity: 0.22; }}
      50% {{ transform: scaleX(0.90); opacity: 0.12; }}
    }}
    @keyframes {p}Blink {{
      0%, 91%, 97%, 100% {{ opacity: 0; }}
      92.5%, 95.5% {{ opacity: 1; }}
    }}
    @keyframes {p}Cursor {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    @keyframes {p}Pulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .boar-float, .boar-shadow, .boar-blink, .cursor-blink, .dot-pulse {{
        animation: none;
      }}
      .boar-blink {{ opacity: 0; }}
      .cursor-blink, .dot-pulse {{ opacity: 1; }}
    }}
  </style>

  <!-- Left: Open-Canvas Pixel Wild Boar Mascot -->
  <g id="{p}-mascot">
    <circle cx="102" cy="84" r="74" fill="url(#{p}-boar-glow)"/>
    <ellipse class="boar-shadow" cx="102" cy="148" rx="38" ry="4.2" fill="{t['shadow']}" opacity="0.20"/>
    <g transform="translate(22, 4)">
      <g class="boar-float">
        <g transform="scale(0.625)" shape-rendering="crispEdges">
{boar_markup}
          <g class="boar-blink">
            <rect x="64" y="120" width="16" height="8" fill="#a45e2b"/>
            <rect x="176" y="120" width="16" height="8" fill="#a45e2b"/>
          </g>
        </g>
      </g>
    </g>
  </g>

  <!-- Right: Minimalist Editorial Identity -->
  <g id="{p}-identity">
    <!-- Subtle harmonic wave accent (top-right) -->
    <g opacity="0.72">
      <path d="{wave_path_1}" fill="none" stroke="url(#{p}-wave-grad)" stroke-width="1.35" stroke-linecap="round"/>
      <path d="{wave_path_2}" fill="none" stroke="url(#{p}-wave-grad)" stroke-width="0.95" stroke-dasharray="2.5 3.5" stroke-linecap="round"/>
    </g>

    <!-- Eyebrow -->
    <circle class="dot-pulse" cx="216" cy="34" r="3" fill="{t['teal']}"/>
    <text x="227" y="38" class="eyebrow" fill="{t['ink_muted']}">XUNHAOZ · TAIPEI</text>

    <!-- Name -->
    <text x="212" y="79">
      <tspan class="name-en" fill="{t['ink']}">Xunhaoz</tspan>
      <tspan dx="8" class="name-zh" fill="{t['hairline']}">/</tspan>
      <tspan dx="8" class="name-zh" fill="{t['ink_secondary']}">張勛皓</tspan>
    </text>

    <!-- Core Domains -->
    <text x="214" y="109" class="domain-line" fill="{t['ink_secondary']}">
      <tspan>Full-Stack Self-Hosting</tspan>
      <tspan fill="{t['cobalt']}"> · </tspan>
      <tspan>System Design</tspan>
      <tspan fill="{t['teal']}"> · </tspan>
      <tspan>ML &amp; DL</tspan>
      <tspan fill="{t['amber']}"> · </tspan>
      <tspan>Quant &amp; Econometrics</tspan>
      <tspan fill="{t['violet']}"> · </tspan>
      <tspan>Quantum</tspan>
    </text>

    <!-- Quiet Personal Monospace Note -->
    <text x="214" y="136" class="mono-note" fill="{t['ink_muted']}">
      <tspan fill="{t['ink_faint']}">// </tspan>
      <tspan>好想變電神 · building, modeling &amp; self-hosting </tspan>
      <tspan class="cursor-blink" fill="{t['cobalt']}">▌</tspan>
    </text>
  </g>

  <!-- Bottom Fading Hairline -->
  <line x1="16" y1="168" x2="824" y2="168" stroke="url(#{p}-rule)" stroke-width="1"/>
</svg>
"""


def render_interests(theme_name: str) -> str:
    """Render frameless, non-card 2x2 technical schematic SVG (840 x 476)."""
    t = THEMES[theme_name]
    p = f"in-{t['prefix']}"

    # --- Q2 Neural Network geometry (local coords dx=0..384, dy=0..190) ---
    layers = [
        [(26, 34), (26, 58), (26, 82)],
        [(84, 22), (84, 46), (84, 70), (84, 94)],
        [(142, 22), (142, 46), (142, 70), (142, 94)],
        [(196, 44), (196, 72)],
    ]
    active_edges = {
        (0, 0, 1),
        (0, 1, 2),
        (0, 2, 2),
        (1, 1, 1),
        (1, 2, 1),
        (1, 2, 2),
        (2, 1, 0),
        (2, 2, 1),
    }
    nn_edges_passive: list[str] = []
    nn_edges_active: list[str] = []
    for li in range(len(layers) - 1):
        for i, (x1, y1) in enumerate(layers[li]):
            for j, (x2, y2) in enumerate(layers[li + 1]):
                if (li, i, j) in active_edges:
                    nn_edges_active.append(
                        f'        <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
                        f'stroke="{t["teal"]}" stroke-width="1.25" stroke-opacity="0.78" class="synapse-flow"/>'
                    )
                else:
                    nn_edges_passive.append(
                        f'        <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
                        f'stroke="{t["ink_muted"]}" stroke-width="0.75" stroke-opacity="{t["edge_opacity"]}"/>'
                    )

    nn_nodes: list[str] = []
    layer_colors = [t["cobalt"], t["teal"], t["teal"], t["cobalt"]]
    for li, pts in enumerate(layers):
        col = layer_colors[li]
        for x, y in pts:
            nn_nodes.append(
                f'        <circle cx="{x}" cy="{y}" r="4.2" fill="{t["node_fill"]}" '
                f'stroke="{col}" stroke-width="1.45"/>'
            )

    # --- Q2 Loss convergence curve (local x=242..366, y=26..98) ---
    loss_pts = []
    loss_dots = []
    for step in range(0, 33):
        u = step / 32.0
        lx = 246.0 + u * 114.0
        ly = 91.0 - 61.0 * math.exp(-3.4 * u) + 1.8 * math.sin(u * 14.0) * math.exp(-2.2 * u)
        loss_pts.append(f"{lx:.1f},{ly:.1f}")
        if step in (0, 5, 11, 19, 32):
            loss_dots.append((lx, ly, step == 32))
    loss_line_d = "M " + " L ".join(loss_pts)
    loss_area_d = f"M 246.0,96.0 L " + " L ".join(loss_pts) + " L 360.0,96.0 Z"

    loss_dot_svg: list[str] = []
    for lx, ly, is_min in loss_dots:
        if is_min:
            loss_dot_svg.append(
                f'        <circle cx="{lx:.1f}" cy="{ly:.1f}" r="6" fill="{t["teal"]}" opacity="0.18" class="soft-pulse"/>'
            )
            loss_dot_svg.append(
                f'        <circle cx="{lx:.1f}" cy="{ly:.1f}" r="3.1" fill="{t["teal"]}"/>'
            )
        else:
            loss_dot_svg.append(
                f'        <circle cx="{lx:.1f}" cy="{ly:.1f}" r="2.2" fill="{t["node_fill"]}" '
                f'stroke="{t["cobalt"]}" stroke-width="1.2"/>'
            )

    # --- Q3 Time series + Econometric forecast fan (local x=22..368, y=22..100) ---
    # Organic stochastic drift + volatility clustering
    obs_y_offsets = [
        -1.0, -3.2, -2.0, -6.4, -5.0, -3.5, -8.2, -11.5, -9.8, -12.6,
        -10.2, -7.8, -13.4, -17.2, -15.5, -19.8, -18.0, -22.5, -26.2, -23.0,
        -21.2, -25.8, -28.4, -27.0, -31.8, -34.2, -31.0, -35.6, -33.8, -37.2,
    ]
    obs_pts = []
    trend_pts = []
    vol_bars = []
    for idx, dy_val in enumerate(obs_y_offsets):
        tx = 28.0 + idx * 7.4
        ty = 83.0 + dy_val
        obs_pts.append(f"{tx:.1f},{ty:.1f}")
        trend_y = 83.0 - idx * 1.24 - 1.5 * math.sin(idx * 0.35)
        trend_pts.append(f"{tx:.1f},{trend_y:.1f}")
        # Subtle GARCH-like volatility ticks along baseline
        vol_h = 3.5 + abs(dy_val - (-idx * 1.24)) * 1.45
        vol_bars.append(
            f'        <line x1="{tx:.1f}" y1="100" x2="{tx:.1f}" y2="{100.0 - min(vol_h, 14.0):.1f}" '
            f'stroke="{t["amber"]}" stroke-width="1.6" stroke-opacity="0.32" stroke-linecap="round"/>'
        )
    horizon_x = 28.0 + (len(obs_y_offsets) - 1) * 7.4  # 242.6
    horizon_y = 83.0 + obs_y_offsets[-1]  # 45.8
    obs_path = "M " + " L ".join(obs_pts)
    trend_path = "M " + " L ".join(trend_pts)

    # Forecast fan from x=242.6 to x=360
    fc_steps = 12
    fc_mean_pts = [f"{horizon_x:.1f},{horizon_y:.1f}"]
    fan95_top = [f"{horizon_x:.1f},{horizon_y:.1f}"]
    fan95_bot = []
    fan80_top = [f"{horizon_x:.1f},{horizon_y:.1f}"]
    fan80_bot = []
    for k in range(1, fc_steps + 1):
        u = k / fc_steps
        fx = horizon_x + u * (360.0 - horizon_x)
        fy = horizon_y - u * 11.5 - 1.8 * math.sin(u * 3.1)
        spread95 = 24.0 * math.sqrt(u)
        spread80 = 13.5 * math.sqrt(u)
        fc_mean_pts.append(f"{fx:.1f},{fy:.1f}")
        fan95_top.append(f"{fx:.1f},{max(22.0, fy - spread95):.1f}")
        fan95_bot.append(f"{fx:.1f},{min(97.0, fy + spread95):.1f}")
        fan80_top.append(f"{fx:.1f},{max(26.0, fy - spread80):.1f}")
        fan80_bot.append(f"{fx:.1f},{min(94.0, fy + spread80):.1f}")
    fan95_poly = " ".join(fan95_top + list(reversed(fan95_bot)))
    fan80_poly = " ".join(fan80_top + list(reversed(fan80_bot)))
    fc_mean_path = "M " + " L ".join(fc_mean_pts)
    fc_end_x, fc_end_y = fc_mean_pts[-1].split(",")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 476" width="840" height="476" role="img" aria-labelledby="{p}-title {p}-desc">
  <title id="{p}-title">Interests &amp; Disciplines — Systems, ML/DL, Finance &amp; Econometrics, Quantum Computing</title>
  <desc id="{p}-desc">Non-card minimalist technical schematic illustrating Self-Hosted Full-Stack Web, System Design, Machine Learning, Deep Learning, Finance, Econometrics, Time Series Analysis, and Quantum Computing.</desc>
  <defs>
    <linearGradient id="{p}-hrule" x1="16" y1="0" x2="824" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['hairline']}" stop-opacity="0"/>
      <stop offset="6%" stop-color="{t['hairline']}" stop-opacity="1"/>
      <stop offset="94%" stop-color="{t['hairline']}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t['hairline']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="{p}-vrule" x1="0" y1="42" x2="0" y2="458" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['hairline']}" stop-opacity="0"/>
      <stop offset="8%" stop-color="{t['hairline']}" stop-opacity="1"/>
      <stop offset="92%" stop-color="{t['hairline']}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t['hairline']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="{p}-loss-fill" x1="0" y1="28" x2="0" y2="96" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['cobalt']}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{t['cobalt']}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="{p}-bloch-aura" cx="76" cy="58" r="38" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['violet']}" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="{t['violet']}" stop-opacity="0"/>
    </radialGradient>
    <marker id="{p}-arrow-cobalt" viewBox="0 0 8 8" refX="6.5" refY="4" markerWidth="5" markerHeight="5" orient="auto">
      <path d="M 1 1.5 L 6.5 4 L 1 6.5" fill="none" stroke="{t['cobalt']}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>
    </marker>
    <marker id="{p}-arrow-violet" viewBox="0 0 8 8" refX="6" refY="4" markerWidth="5.5" markerHeight="5.5" orient="auto">
      <path d="M 1 1.5 L 6.5 4 L 1 6.5" fill="none" stroke="{t['violet']}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>
    </marker>
  </defs>
  <style>
    .sec-hdr {{
      font-family: {FONT_MONO};
      font-size: 10px;
      font-weight: 600;
      letter-spacing: 1.7px;
    }}
    .q-idx {{
      font-family: {FONT_MONO};
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.4px;
    }}
    .q-title {{
      font-family: {FONT_SANS};
      font-size: 14.5px;
      font-weight: 700;
      letter-spacing: -0.2px;
    }}
    .q-zh {{
      font-family: {FONT_SANS};
      font-size: 12px;
      font-weight: 500;
    }}
    .q-meta {{
      font-family: {FONT_MONO};
      font-size: 9.8px;
      font-weight: 400;
    }}
    .diag-label {{
      font-family: {FONT_MONO};
      font-size: 9px;
      font-weight: 500;
      letter-spacing: 0.5px;
    }}
    .math-note {{
      font-family: {FONT_MONO};
      font-size: 10px;
      font-weight: 500;
    }}
    .flow-line {{
      stroke-dasharray: 4 4;
      animation: {p}Flow 1.8s linear infinite;
    }}
    .synapse-flow {{
      stroke-dasharray: 5 3;
      animation: {p}Synapse 2.6s linear infinite;
    }}
    .soft-pulse {{
      animation: {p}Pulse 3.0s ease-in-out infinite;
    }}
    @keyframes {p}Flow {{
      from {{ stroke-dashoffset: 16; }}
      to {{ stroke-dashoffset: 0; }}
    }}
    @keyframes {p}Synapse {{
      from {{ stroke-dashoffset: 16; }}
      to {{ stroke-dashoffset: 0; }}
    }}
    @keyframes {p}Pulse {{
      0%, 100% {{ opacity: 0.24; }}
      50% {{ opacity: 0.06; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .flow-line, .synapse-flow, .soft-pulse {{ animation: none; }}
    }}
  </style>

  <!-- Minimal Section Header (Frameless) -->
  <text x="16" y="16" class="sec-hdr" fill="{t['ink_muted']}">FIELDS &amp; CRAFTS</text>
  <text x="824" y="16" text-anchor="end" class="sec-hdr" fill="{t['ink_faint']}">OPEN SCHEMATIC · 01–04</text>
  <line x1="16" y1="26" x2="824" y2="26" stroke="url(#{p}-hrule)" stroke-width="1"/>

  <!-- Open Editorial Crosshair Dividers (Zero Cards) -->
  <line x1="420" y1="42" x2="420" y2="458" stroke="url(#{p}-vrule)" stroke-width="1"/>
  <line x1="16" y1="248" x2="824" y2="248" stroke="url(#{p}-hrule)" stroke-width="1"/>
  <!-- Center Registration Mark (+) -->
  <g stroke="{t['cobalt']}" stroke-width="1.2" opacity="0.55">
    <line x1="414.5" y1="248" x2="425.5" y2="248"/>
    <line x1="420" y1="242.5" x2="420" y2="253.5"/>
  </g>

  <!-- =================================================================== -->
  <!-- 01 · FULL-STACK SELF-HOSTING & SYSTEM DESIGN (x=16..400, y=40..232) -->
  <!-- =================================================================== -->
  <g id="{p}-q1" transform="translate(16, 40)">
    <!-- Open System Topology Schematic -->
    <g id="{p}-sys-diagram">
      <text x="372" y="10" text-anchor="end" class="diag-label" fill="{t['ink_faint']}">CLIENT → PROXY → SERVICES → DB</text>

      <!-- Connecting Paths (Animated Request Flow) -->
      <line x1="78" y1="60" x2="124" y2="60" stroke="{t['cobalt']}" stroke-width="1.3" class="flow-line" marker-end="url(#{p}-arrow-cobalt)"/>
      <!-- Branch to API & Queue -->
      <path d="M 180 60 C 198 60, 198 34, 218 34" fill="none" stroke="{t['cobalt']}" stroke-width="1.2" class="flow-line"/>
      <path d="M 180 60 C 198 60, 198 84, 218 84" fill="none" stroke="{t['teal']}" stroke-width="1.2" class="flow-line"/>
      <!-- Converge to Storage -->
      <path d="M 284 34 C 302 34, 302 56, 320 56" fill="none" stroke="{t['cobalt']}" stroke-width="1.1" stroke-opacity="0.7"/>
      <path d="M 284 84 C 302 84, 302 64, 320 64" fill="none" stroke="{t['teal']}" stroke-width="1.1" stroke-opacity="0.7"/>

      <!-- Node 1: Frontend / Web Client (Wireframe Browser) -->
      <g transform="translate(12, 36)">
        <rect x="0" y="0" width="64" height="46" rx="4" fill="none" stroke="{t['ink_secondary']}" stroke-width="1.25"/>
        <line x1="0" y1="11" x2="64" y2="11" stroke="{t['hairline']}" stroke-width="1"/>
        <circle cx="8" cy="5.5" r="1.4" fill="{t['ink_faint']}"/>
        <circle cx="14" cy="5.5" r="1.4" fill="{t['ink_faint']}"/>
        <circle cx="20" cy="5.5" r="1.4" fill="{t['ink_faint']}"/>
        <line x1="8" y1="21" x2="36" y2="21" stroke="{t['cobalt']}" stroke-width="1.8" stroke-linecap="round"/>
        <line x1="8" y1="29" x2="54" y2="29" stroke="{t['ink_faint']}" stroke-width="1.2" stroke-linecap="round"/>
        <line x1="8" y1="36" x2="44" y2="36" stroke="{t['ink_faint']}" stroke-width="1.2" stroke-linecap="round"/>
        <text x="32" y="61" text-anchor="middle" class="diag-label" fill="{t['ink_muted']}">WEB UI</text>
      </g>

      <!-- Node 2: Reverse Proxy / Edge Gateway (Open Diamond) -->
      <g transform="translate(154, 60)">
        <polygon points="0,-24 26,0 0,24 -26,0" fill="none" stroke="{t['cobalt']}" stroke-width="1.35"/>
        <polygon points="0,-15 16,0 0,15 -16,0" fill="none" stroke="{t['cobalt']}" stroke-width="0.75" stroke-opacity="0.45"/>
        <circle cx="0" cy="0" r="2.6" fill="{t['cobalt']}"/>
        <text x="0" y="37" text-anchor="middle" class="diag-label" fill="{t['ink_muted']}">EDGE</text>
      </g>

      <!-- Node 3A: Backend API Service -->
      <g transform="translate(220, 20)">
        <rect x="0" y="0" width="64" height="26" rx="3" fill="none" stroke="{t['ink_secondary']}" stroke-width="1.25"/>
        <circle cx="10" cy="13" r="2.4" fill="{t['teal']}"/>
        <line x1="18" y1="10" x2="52" y2="10" stroke="{t['ink_secondary']}" stroke-width="1.3" stroke-linecap="round"/>
        <line x1="18" y1="16" x2="42" y2="16" stroke="{t['ink_faint']}" stroke-width="1.1" stroke-linecap="round"/>
        <text x="32" y="39" text-anchor="middle" class="diag-label" fill="{t['ink_muted']}">API</text>
      </g>

      <!-- Node 3B: Worker / Cache -->
      <g transform="translate(220, 70)">
        <rect x="0" y="0" width="64" height="26" rx="3" fill="none" stroke="{t['ink_secondary']}" stroke-width="1.25"/>
        <line x1="11" y1="7" x2="11" y2="19" stroke="{t['teal']}" stroke-width="1.6" stroke-linecap="round"/>
        <line x1="18" y1="7" x2="18" y2="19" stroke="{t['teal']}" stroke-width="1.6" stroke-linecap="round" opacity="0.75"/>
        <line x1="25" y1="7" x2="25" y2="19" stroke="{t['teal']}" stroke-width="1.6" stroke-linecap="round" opacity="0.5"/>
        <line x1="34" y1="13" x2="54" y2="13" stroke="{t['ink_faint']}" stroke-width="1.2" stroke-linecap="round"/>
        <text x="32" y="39" text-anchor="middle" class="diag-label" fill="{t['ink_muted']}">WORKER</text>
      </g>

      <!-- Node 4: Database (Minimalist Wireframe Cylinder) -->
      <g transform="translate(322, 36)">
        <ellipse cx="22" cy="8" rx="20" ry="6.5" fill="none" stroke="{t['ink_secondary']}" stroke-width="1.25"/>
        <path d="M 2 8 L 2 38 A 20 6.5 0 0 0 42 38 L 42 8" fill="none" stroke="{t['ink_secondary']}" stroke-width="1.25"/>
        <path d="M 2 23 A 20 6.5 0 0 0 42 23" fill="none" stroke="{t['hairline']}" stroke-width="1"/>
        <text x="22" y="61" text-anchor="middle" class="diag-label" fill="{t['ink_muted']}">STORAGE</text>
      </g>
    </g>

    <!-- Editorial Labels -->
    <text x="0" y="138" class="q-idx" fill="{t['cobalt']}">01</text>
    <text x="24" y="138" class="q-title" fill="{t['ink']}">Full-Stack Self-Hosting &amp; System Design</text>
    <text x="24" y="159" class="q-zh" fill="{t['ink_secondary']}">自己部署網頁前後端 · 系統架構設計</text>
    <text x="24" y="179" class="q-meta" fill="{t['ink_muted']}">Frontend ↔ Backend · Containers · Proxy · Reliability</text>
  </g>

  <!-- =================================================================== -->
  <!-- 02 · MACHINE LEARNING & DEEP LEARNING (x=440..824, y=40..232)       -->
  <!-- =================================================================== -->
  <g id="{p}-q2" transform="translate(440, 40)">
    <g id="{p}-ml-diagram">
      <!-- Left: 4-Layer Neural Network Graph -->
      <g id="{p}-nn">
{chr(10).join(nn_edges_passive)}
{chr(10).join(nn_edges_active)}
{chr(10).join(nn_nodes)}
        <text x="26" y="112" text-anchor="middle" class="diag-label" fill="{t['ink_faint']}">x</text>
        <text x="84" y="112" text-anchor="middle" class="diag-label" fill="{t['ink_faint']}">h₁</text>
        <text x="142" y="112" text-anchor="middle" class="diag-label" fill="{t['ink_faint']}">h₂</text>
        <text x="196" y="112" text-anchor="middle" class="diag-label" fill="{t['ink_faint']}">ŷ</text>
      </g>

      <!-- Right: Optimization / Loss Descent Curve -->
      <g id="{p}-loss">
        <text x="366" y="18" text-anchor="end" class="math-note" fill="{t['ink_muted']}">θ ← θ − η∇L(θ)</text>
        <!-- Minimalist L-axes -->
        <line x1="244" y1="24" x2="244" y2="96" stroke="{t['hairline']}" stroke-width="1"/>
        <line x1="244" y1="96" x2="366" y2="96" stroke="{t['hairline']}" stroke-width="1"/>
        <line x1="244" y1="50" x2="366" y2="50" stroke="{t['hairline_soft']}" stroke-width="0.9" stroke-dasharray="2 4"/>
        <line x1="244" y1="74" x2="366" y2="74" stroke="{t['hairline_soft']}" stroke-width="0.9" stroke-dasharray="2 4"/>
        <!-- Soft Gradient Under Curve -->
        <path d="{loss_area_d}" fill="url(#{p}-loss-fill)"/>
        <!-- Convergence Curve -->
        <path d="{loss_line_d}" fill="none" stroke="{t['cobalt']}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
{chr(10).join(loss_dot_svg)}
        <text x="244" y="112" class="diag-label" fill="{t['ink_faint']}">L(θ)</text>
        <text x="366" y="112" text-anchor="end" class="diag-label" fill="{t['ink_faint']}">epoch</text>
      </g>
    </g>

    <!-- Editorial Labels -->
    <text x="0" y="138" class="q-idx" fill="{t['teal']}">02</text>
    <text x="24" y="138" class="q-title" fill="{t['ink']}">Machine Learning &amp; Deep Learning</text>
    <text x="24" y="159" class="q-zh" fill="{t['ink_secondary']}">機器學習 · 深度學習與表徵建模</text>
    <text x="24" y="179" class="q-meta" fill="{t['ink_muted']}">Neural Nets · Optimization · Generalization · Inference</text>
  </g>

  <!-- =================================================================== -->
  <!-- 03 · FINANCE, ECONOMETRICS & TIME SERIES (x=16..400, y=266..458)    -->
  <!-- =================================================================== -->
  <g id="{p}-q3" transform="translate(16, 266)">
    <g id="{p}-quant-diagram">
      <!-- Econometric Specification Formula -->
      <text x="28" y="18" class="math-note" fill="{t['ink_muted']}">yₜ = α + φyₜ₋₁ + β′xₜ + εₜ</text>

      <!-- Minimalist Axes & Subtle Grid -->
      <line x1="20" y1="26" x2="20" y2="100" stroke="{t['hairline']}" stroke-width="1"/>
      <line x1="20" y1="100" x2="368" y2="100" stroke="{t['hairline']}" stroke-width="1"/>
      <line x1="20" y1="46" x2="368" y2="46" stroke="{t['hairline_soft']}" stroke-width="0.9" stroke-dasharray="2 4"/>
      <line x1="20" y1="73" x2="368" y2="73" stroke="{t['hairline_soft']}" stroke-width="0.9" stroke-dasharray="2 4"/>

      <!-- Subtle Return / Volatility Ticks -->
{chr(10).join(vol_bars)}

      <!-- Forecast Confidence Fan (95% and 80% intervals) -->
      <polygon points="{fan95_poly}" fill="{t['cobalt']}" fill-opacity="{t['fan_outer_opacity']}"/>
      <polygon points="{fan80_poly}" fill="{t['cobalt']}" fill-opacity="{t['fan_inner_opacity']}"/>

      <!-- Horizon Marker (t = T) -->
      <line x1="{horizon_x:.1f}" y1="26" x2="{horizon_x:.1f}" y2="100" stroke="{t['hairline']}" stroke-width="1" stroke-dasharray="3 3"/>
      <text x="{horizon_x:.1f}" y="112" text-anchor="middle" class="diag-label" fill="{t['ink_faint']}">T</text>

      <!-- Smooth Trend / State-Space Estimate -->
      <path d="{trend_path}" fill="none" stroke="{t['teal']}" stroke-width="1.2" stroke-opacity="0.7" stroke-linecap="round"/>

      <!-- Observed Historical Series -->
      <path d="{obs_path}" fill="none" stroke="{t['cobalt']}" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"/>

      <!-- Forecast Mean Path -->
      <path d="{fc_mean_path}" fill="none" stroke="{t['cobalt']}" stroke-width="1.5" stroke-dasharray="4 3" stroke-linecap="round"/>
      <circle cx="{fc_end_x}" cy="{fc_end_y}" r="5.5" fill="{t['cobalt']}" opacity="0.20" class="soft-pulse"/>
      <circle cx="{fc_end_x}" cy="{fc_end_y}" r="2.8" fill="{t['cobalt']}"/>

      <text x="366" y="112" text-anchor="end" class="diag-label" fill="{t['ink_faint']}">t + h</text>
      <text x="356" y="25" text-anchor="end" class="diag-label" fill="{t['cobalt']}">ŷₜ₊ₕ ± CI</text>
    </g>

    <!-- Editorial Labels -->
    <text x="0" y="138" class="q-idx" fill="{t['amber']}">03</text>
    <text x="24" y="138" class="q-title" fill="{t['ink']}">Finance, Econometrics &amp; Time Series</text>
    <text x="24" y="159" class="q-zh" fill="{t['ink_secondary']}">財務金融 · 計量經濟學 · 時間序列分析</text>
    <text x="24" y="179" class="q-meta" fill="{t['ink_muted']}">Asset Pricing · Causal Inference · ARIMA · GARCH</text>
  </g>

  <!-- =================================================================== -->
  <!-- 04 · QUANTUM COMPUTING (x=440..824, y=266..458)                     -->
  <!-- =================================================================== -->
  <g id="{p}-q4" transform="translate(440, 266)">
    <g id="{p}-quantum-diagram">
      <!-- Left: Minimalist 3D Wireframe Bloch Sphere -->
      <g id="{p}-bloch">
        <circle cx="76" cy="58" r="36" fill="url(#{p}-bloch-aura)"/>
        <!-- Outer Sphere -->
        <circle cx="76" cy="58" r="36" fill="none" stroke="{t['ink_secondary']}" stroke-width="1.15" stroke-opacity="0.72"/>
        <!-- Equatorial Ellipse (Back dashed, front solid) -->
        <path d="M 40 58 A 36 11.5 0 0 1 112 58" fill="none" stroke="{t['hairline']}" stroke-width="0.95" stroke-dasharray="2.5 2.5"/>
        <path d="M 40 58 A 36 11.5 0 0 0 112 58" fill="none" stroke="{t['ink_muted']}" stroke-width="0.95" stroke-opacity="0.75"/>
        <!-- Meridian Ellipse -->
        <ellipse cx="76" cy="58" rx="14" ry="36" fill="none" stroke="{t['hairline']}" stroke-width="0.8" stroke-dasharray="2 3" stroke-opacity="0.7"/>
        <!-- Orthogonal Axes -->
        <line x1="76" y1="16" x2="76" y2="100" stroke="{t['hairline']}" stroke-width="0.9"/>
        <line x1="36" y1="58" x2="116" y2="58" stroke="{t['hairline']}" stroke-width="0.9"/>
        <line x1="76" y1="58" x2="54" y2="75" stroke="{t['hairline']}" stroke-width="0.9"/>
        <!-- Ket Poles -->
        <text x="76" y="13" text-anchor="middle" class="diag-label" fill="{t['ink_muted']}">|0⟩</text>
        <text x="76" y="111" text-anchor="middle" class="diag-label" fill="{t['ink_muted']}">|1⟩</text>
        <!-- State Vector |ψ⟩ -->
        <line x1="76" y1="58" x2="99" y2="35" stroke="{t['violet']}" stroke-width="1.75" stroke-linecap="round" marker-end="url(#{p}-arrow-violet)"/>
        <circle cx="101" cy="33" r="6" fill="{t['violet']}" opacity="0.22" class="soft-pulse"/>
        <circle cx="101" cy="33" r="2.8" fill="{t['violet']}"/>
        <text x="111" y="31" class="math-note" fill="{t['violet']}">|ψ⟩</text>
      </g>

      <!-- Right: 2-Qubit Bell State Quantum Circuit -->
      <g id="{p}-circuit">
        <!-- Qubit 0 Wire -->
        <text x="156" y="45" class="math-note" fill="{t['ink_muted']}">|0⟩</text>
        <line x1="178" y1="41" x2="206" y2="41" stroke="{t['ink_secondary']}" stroke-width="1.15"/>
        <line x1="234" y1="41" x2="356" y2="41" stroke="{t['ink_secondary']}" stroke-width="1.15"/>

        <!-- Hadamard Gate H (Wireframe Open Square) -->
        <rect x="206" y="27" width="28" height="28" rx="3" fill="{t['node_fill']}" stroke="{t['violet']}" stroke-width="1.4"/>
        <text x="220" y="45.5" text-anchor="middle" class="math-note" fill="{t['violet']}">H</text>

        <!-- Qubit 1 Wire -->
        <text x="156" y="81" class="math-note" fill="{t['ink_muted']}">|0⟩</text>
        <line x1="178" y1="77" x2="356" y2="77" stroke="{t['ink_secondary']}" stroke-width="1.15"/>

        <!-- CNOT Entanglement Gate -->
        <line x1="280" y1="41" x2="280" y2="85.5" stroke="{t['cobalt']}" stroke-width="1.4"/>
        <circle cx="280" cy="41" r="4" fill="{t['cobalt']}"/>
        <circle cx="280" cy="77" r="8.5" fill="{t['node_fill']}" stroke="{t['cobalt']}" stroke-width="1.4"/>
        <line x1="271.5" y1="77" x2="288.5" y2="77" stroke="{t['cobalt']}" stroke-width="1.35"/>
        <line x1="280" y1="68.5" x2="280" y2="85.5" stroke="{t['cobalt']}" stroke-width="1.35"/>

        <!-- Measurement / Phase Indicator on Right -->
        <circle cx="332" cy="41" r="2.4" fill="{t['teal']}"/>
        <circle cx="332" cy="77" r="2.4" fill="{t['teal']}"/>
        <line x1="332" y1="43.4" x2="332" y2="74.6" stroke="{t['teal']}" stroke-width="1" stroke-dasharray="2 2.5" opacity="0.75"/>

        <!-- Bell State Formula -->
        <text x="266" y="108" text-anchor="middle" class="math-note" fill="{t['ink_muted']}">|Φ⁺⟩ = (|00⟩ + |11⟩) / √2</text>
      </g>
    </g>

    <!-- Editorial Labels -->
    <text x="0" y="138" class="q-idx" fill="{t['violet']}">04</text>
    <text x="24" y="138" class="q-title" fill="{t['ink']}">Quantum Computing</text>
    <text x="24" y="159" class="q-zh" fill="{t['ink_secondary']}">量子計算 · 量子電路與演算法探索</text>
    <text x="24" y="179" class="q-meta" fill="{t['ink_muted']}">Qubits · Superposition · Entanglement · Quantum Circuits</text>
  </g>
</svg>
"""


def main() -> int:
    boar_layers = load_pixel_boar_layers(BOAR_SVG)
    for theme in ("light", "dark"):
        hero_svg = render_hero(theme, boar_layers)
        (ASSETS / f"hero-{theme}.svg").write_text(hero_svg, encoding="utf-8")
        interests_svg = render_interests(theme)
        (ASSETS / f"interests-{theme}.svg").write_text(interests_svg, encoding="utf-8")
    print("Generated hero-light.svg, hero-dark.svg, interests-light.svg, interests-dark.svg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
