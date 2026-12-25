#!/usr/bin/env python3
"""Generate responsive, mobile-friendly frameless dual-theme SVG assets for Xunhaoz's GitHub Profile.

Generates:
  - assets/hero-light.svg, assets/hero-dark.svg              (520 x 176 — crisp on mobile & desktop)
  - assets/interest-01-light.svg, assets/interest-01-dark.svg (400 x 236 — wraps 2x2 desktop -> 1-col mobile)
  - assets/interest-02-light.svg, assets/interest-02-dark.svg (400 x 236)
  - assets/interest-03-light.svg, assets/interest-03-dark.svg (400 x 236)
  - assets/interest-04-light.svg, assets/interest-04-dark.svg (400 x 236)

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
        "ink_muted": "#526071",
        "ink_faint": "#7b8a9e",
        "hairline": "#cbd5e1",
        "hairline_soft": "#e2e8f0",
        "cobalt": "#0066e0",
        "teal": "#009975",
        "violet": "#5b5ce6",
        "amber": "#c77800",
        "boar_glow": "#0066e0",
        "boar_glow_opacity": "0.08",
        "shadow": "#475569",
        "node_fill": "#ffffff",
        "fan_outer_opacity": "0.10",
        "fan_inner_opacity": "0.19",
        "edge_opacity": "0.28",
    },
    "dark": {
        "prefix": "d",
        "ink": "#f1f5f9",
        "ink_secondary": "#cbd5e1",
        "ink_muted": "#94a3b8",
        "ink_faint": "#72829a",
        "hairline": "#2d3a4f",
        "hairline_soft": "#1f2b3d",
        "cobalt": "#60a5fa",
        "teal": "#2dd4bf",
        "violet": "#a5b4fc",
        "amber": "#fbbf24",
        "boar_glow": "#2dd4bf",
        "boar_glow_opacity": "0.12",
        "shadow": "#020617",
        "node_fill": "#0d1117",
        "fan_outer_opacity": "0.13",
        "fan_inner_opacity": "0.24",
        "edge_opacity": "0.28",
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
    """Render mobile-friendly frameless minimalist Hero SVG (520 x 176)."""
    t = THEMES[theme_name]
    p = f"hr-{t['prefix']}"
    boar_markup = render_boar_markup(boar_layers, p)

    # Subtle harmonic wave accent in top-right (x=422..510)
    wave_pts_1 = []
    wave_pts_2 = []
    for i in range(0, 33):
        x = 422.0 + i * 2.75
        phase = i / 32.0 * 2.0 * math.pi
        y1 = 28.0 + math.sin(phase * 1.5) * 6.0 * math.sin(i / 32.0 * math.pi)
        y2 = 28.0 + math.cos(phase * 1.5 + 0.7) * 4.2 * math.sin(i / 32.0 * math.pi)
        wave_pts_1.append(f"{x:.1f},{y1:.1f}")
        wave_pts_2.append(f"{x:.1f},{y2:.1f}")
    wave_path_1 = "M " + " L ".join(wave_pts_1)
    wave_path_2 = "M " + " L ".join(wave_pts_2)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 176" width="520" height="176" role="img" aria-labelledby="{p}-title {p}-desc">
  <title id="{p}-title">Xunhaoz · 張勛皓 — Systems, ML &amp; DL, Quantitative Finance &amp; Econometrics, Quantum Computing</title>
  <desc id="{p}-desc">Minimalist frameless GitHub profile hero with the Pixel Wild Boar mascot and domain overview.</desc>
  <defs>
    <radialGradient id="{p}-boar-glow" cx="76" cy="84" r="68" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['boar_glow']}" stop-opacity="{t['boar_glow_opacity']}"/>
      <stop offset="100%" stop-color="{t['boar_glow']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="{p}-rule" x1="8" y1="0" x2="512" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['hairline']}" stop-opacity="0"/>
      <stop offset="8%" stop-color="{t['hairline']}" stop-opacity="1"/>
      <stop offset="92%" stop-color="{t['hairline']}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t['hairline']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="{p}-wave-grad" x1="422" y1="0" x2="510" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['cobalt']}" stop-opacity="0"/>
      <stop offset="30%" stop-color="{t['cobalt']}" stop-opacity="0.65"/>
      <stop offset="70%" stop-color="{t['teal']}" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="{t['violet']}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
    .eyebrow {{
      font-family: {FONT_MONO};
      font-size: 11px;
      font-weight: 600;
      letter-spacing: 1.4px;
    }}
    .name-en {{
      font-family: {FONT_SANS};
      font-size: 31px;
      font-weight: 700;
      letter-spacing: -0.6px;
    }}
    .name-zh {{
      font-family: {FONT_SANS};
      font-size: 24px;
      font-weight: 500;
      letter-spacing: 0.3px;
    }}
    .domain-line {{
      font-family: {FONT_SANS};
      font-size: 14px;
      font-weight: 500;
    }}
    .mono-note {{
      font-family: {FONT_MONO};
      font-size: 12.5px;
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
    <circle cx="76" cy="84" r="66" fill="url(#{p}-boar-glow)"/>
    <ellipse class="boar-shadow" cx="76" cy="144" rx="34" ry="4" fill="{t['shadow']}" opacity="0.20"/>
    <g transform="translate(4, 12)">
      <g class="boar-float">
        <g transform="scale(0.5625)" shape-rendering="crispEdges">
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
    <g opacity="0.78">
      <path d="{wave_path_1}" fill="none" stroke="url(#{p}-wave-grad)" stroke-width="1.45" stroke-linecap="round"/>
      <path d="{wave_path_2}" fill="none" stroke="url(#{p}-wave-grad)" stroke-width="1.05" stroke-dasharray="2.5 3.5" stroke-linecap="round"/>
    </g>

    <!-- Eyebrow -->
    <circle class="dot-pulse" cx="168" cy="27" r="3.2" fill="{t['teal']}"/>
    <text x="180" y="31" class="eyebrow" fill="{t['ink_muted']}">XUNHAOZ · TAIPEI</text>

    <!-- Name -->
    <text x="164" y="69">
      <tspan class="name-en" fill="{t['ink']}">Xunhaoz</tspan>
      <tspan dx="6" class="name-zh" fill="{t['hairline']}">/</tspan>
      <tspan dx="6" class="name-zh" fill="{t['ink_secondary']}">張勛皓</tspan>
    </text>

    <!-- Two-Line Domains (Crisp on Mobile) -->
    <text x="166" y="99" class="domain-line" fill="{t['ink_secondary']}">
      <tspan>Self-Hosting</tspan>
      <tspan fill="{t['cobalt']}"> · </tspan>
      <tspan>System Design</tspan>
      <tspan fill="{t['teal']}"> · </tspan>
      <tspan>ML &amp; DL</tspan>
    </text>
    <text x="166" y="121" class="domain-line" fill="{t['ink_secondary']}">
      <tspan>Finance &amp; Econometrics</tspan>
      <tspan fill="{t['violet']}"> · </tspan>
      <tspan>Quantum</tspan>
    </text>

    <!-- Quiet Personal Monospace Note -->
    <text x="166" y="148" class="mono-note" fill="{t['ink_muted']}">
      <tspan fill="{t['ink_faint']}">// </tspan>
      <tspan>好想變電神 · building &amp; modeling </tspan>
      <tspan class="cursor-blink" fill="{t['cobalt']}">▌</tspan>
    </text>
  </g>

  <!-- Bottom Fading Hairline -->
  <line x1="8" y1="172" x2="512" y2="172" stroke="url(#{p}-rule)" stroke-width="1.1"/>
</svg>
"""


def wrap_interest_svg(
    p: str,
    t: dict[str, str],
    idx: str,
    idx_color: str,
    title_en: str,
    title_zh: str,
    meta: str,
    aria_title: str,
    aria_desc: str,
    extra_defs: str,
    diagram_body: str,
) -> str:
    """Wrap one frameless, non-card technical schematic module (400 x 236)."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 236" width="400" height="236" role="img" aria-labelledby="{p}-title {p}-desc">
  <title id="{p}-title">{html.escape(aria_title, quote=True)}</title>
  <desc id="{p}-desc">{html.escape(aria_desc, quote=True)}</desc>
  <defs>
    <linearGradient id="{p}-rule" x1="8" y1="0" x2="392" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['hairline']}" stop-opacity="0"/>
      <stop offset="8%" stop-color="{t['hairline']}" stop-opacity="1"/>
      <stop offset="92%" stop-color="{t['hairline']}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t['hairline']}" stop-opacity="0"/>
    </linearGradient>
{extra_defs}
  </defs>
  <style>
    .q-idx {{
      font-family: {FONT_MONO};
      font-size: 13px;
      font-weight: 700;
      letter-spacing: 0.4px;
    }}
    .q-title {{
      font-family: {FONT_SANS};
      font-size: 16.5px;
      font-weight: 700;
      letter-spacing: -0.25px;
    }}
    .q-zh {{
      font-family: {FONT_SANS};
      font-size: 13.5px;
      font-weight: 500;
    }}
    .q-meta {{
      font-family: {FONT_MONO};
      font-size: 11px;
      font-weight: 400;
    }}
    .diag-label {{
      font-family: {FONT_MONO};
      font-size: 10.5px;
      font-weight: 600;
      letter-spacing: 0.4px;
    }}
    .math-note {{
      font-family: {FONT_MONO};
      font-size: 11.5px;
      font-weight: 500;
    }}
    .flow-line {{
      stroke-dasharray: 4.5 4;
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
      from {{ stroke-dashoffset: 17; }}
      to {{ stroke-dashoffset: 0; }}
    }}
    @keyframes {p}Synapse {{
      from {{ stroke-dashoffset: 16; }}
      to {{ stroke-dashoffset: 0; }}
    }}
    @keyframes {p}Pulse {{
      0%, 100% {{ opacity: 0.26; }}
      50% {{ opacity: 0.07; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .flow-line, .synapse-flow, .soft-pulse {{ animation: none; }}
    }}
  </style>

  <!-- Frameless Top Hairline -->
  <line x1="8" y1="2" x2="392" y2="2" stroke="url(#{p}-rule)" stroke-width="1.1"/>

  <!-- Open Vector Diagram -->
{diagram_body}

  <!-- Editorial Labels (Large, Mobile-Readable) -->
  <text x="10" y="168" class="q-idx" fill="{idx_color}">{idx}</text>
  <text x="36" y="168" class="q-title" fill="{t['ink']}">{title_en}</text>
  <text x="36" y="193" class="q-zh" fill="{t['ink_secondary']}">{title_zh}</text>
  <text x="36" y="216" class="q-meta" fill="{t['ink_muted']}">{meta}</text>
</svg>
"""


def render_interest_01(theme_name: str) -> str:
    """01: Full-Stack Self-Hosting & System Design (400 x 236)."""
    t = THEMES[theme_name]
    p = f"i1-{t['prefix']}"
    defs = f"""    <marker id="{p}-arr" viewBox="0 0 8 8" refX="6.5" refY="4" markerWidth="5.5" markerHeight="5.5" orient="auto">
      <path d="M 1 1.5 L 6.5 4 L 1 6.5" fill="none" stroke="{t['cobalt']}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
    </marker>"""

    body = f"""  <g id="{p}-diagram" transform="translate(8, 12)">
    <text x="380" y="14" text-anchor="end" class="diag-label" fill="{t['ink_faint']}">CLIENT → PROXY → SVC → DB</text>

    <!-- Animated Request Flow Paths -->
    <line x1="82" y1="68" x2="128" y2="68" stroke="{t['cobalt']}" stroke-width="1.65" class="flow-line" marker-end="url(#{p}-arr)"/>
    <path d="M 186 68 C 204 68, 204 42, 224 42" fill="none" stroke="{t['cobalt']}" stroke-width="1.55" class="flow-line"/>
    <path d="M 186 68 C 204 68, 204 94, 224 94" fill="none" stroke="{t['teal']}" stroke-width="1.55" class="flow-line"/>
    <path d="M 294 42 C 312 42, 312 64, 330 64" fill="none" stroke="{t['cobalt']}" stroke-width="1.4" stroke-opacity="0.78"/>
    <path d="M 294 94 C 312 94, 312 72, 330 72" fill="none" stroke="{t['teal']}" stroke-width="1.4" stroke-opacity="0.78"/>

    <!-- Node 1: Frontend Web UI -->
    <g transform="translate(10, 42)">
      <rect x="0" y="0" width="68" height="50" rx="5" fill="none" stroke="{t['ink_secondary']}" stroke-width="1.6"/>
      <line x1="0" y1="12" x2="68" y2="12" stroke="{t['hairline']}" stroke-width="1.2"/>
      <circle cx="9" cy="6" r="1.6" fill="{t['ink_faint']}"/>
      <circle cx="16" cy="6" r="1.6" fill="{t['ink_faint']}"/>
      <circle cx="23" cy="6" r="1.6" fill="{t['ink_faint']}"/>
      <line x1="9" y1="23" x2="39" y2="23" stroke="{t['cobalt']}" stroke-width="2.1" stroke-linecap="round"/>
      <line x1="9" y1="32" x2="57" y2="32" stroke="{t['ink_faint']}" stroke-width="1.4" stroke-linecap="round"/>
      <line x1="9" y1="40" x2="46" y2="40" stroke="{t['ink_faint']}" stroke-width="1.4" stroke-linecap="round"/>
      <text x="34" y="68" text-anchor="middle" class="diag-label" fill="{t['ink_muted']}">WEB UI</text>
    </g>

    <!-- Node 2: Reverse Proxy / Edge -->
    <g transform="translate(158, 68)">
      <polygon points="0,-26 28,0 0,26 -28,0" fill="none" stroke="{t['cobalt']}" stroke-width="1.65"/>
      <polygon points="0,-16 17,0 0,16 -17,0" fill="none" stroke="{t['cobalt']}" stroke-width="0.9" stroke-opacity="0.48"/>
      <circle cx="0" cy="0" r="3.2" fill="{t['cobalt']}"/>
      <text x="0" y="42" text-anchor="middle" class="diag-label" fill="{t['ink_muted']}">EDGE</text>
    </g>

    <!-- Node 3A: Backend API -->
    <g transform="translate(226, 27)">
      <rect x="0" y="0" width="68" height="28" rx="4" fill="none" stroke="{t['ink_secondary']}" stroke-width="1.55"/>
      <circle cx="11" cy="14" r="2.8" fill="{t['teal']}"/>
      <line x1="20" y1="11" x2="56" y2="11" stroke="{t['ink_secondary']}" stroke-width="1.6" stroke-linecap="round"/>
      <line x1="20" y1="17" x2="45" y2="17" stroke="{t['ink_faint']}" stroke-width="1.3" stroke-linecap="round"/>
      <text x="34" y="42" text-anchor="middle" class="diag-label" fill="{t['ink_muted']}">API</text>
    </g>

    <!-- Node 3B: Worker / Cache -->
    <g transform="translate(226, 80)">
      <rect x="0" y="0" width="68" height="28" rx="4" fill="none" stroke="{t['ink_secondary']}" stroke-width="1.55"/>
      <line x1="12" y1="8" x2="12" y2="20" stroke="{t['teal']}" stroke-width="2" stroke-linecap="round"/>
      <line x1="20" y1="8" x2="20" y2="20" stroke="{t['teal']}" stroke-width="2" stroke-linecap="round" opacity="0.75"/>
      <line x1="28" y1="8" x2="28" y2="20" stroke="{t['teal']}" stroke-width="2" stroke-linecap="round" opacity="0.5"/>
      <line x1="37" y1="14" x2="58" y2="14" stroke="{t['ink_faint']}" stroke-width="1.5" stroke-linecap="round"/>
      <text x="34" y="43" text-anchor="middle" class="diag-label" fill="{t['ink_muted']}">WORKER</text>
    </g>

    <!-- Node 4: Database -->
    <g transform="translate(332, 42)">
      <ellipse cx="23" cy="8" rx="21" ry="7" fill="none" stroke="{t['ink_secondary']}" stroke-width="1.55"/>
      <path d="M 2 8 L 2 41 A 21 7 0 0 0 44 41 L 44 8" fill="none" stroke="{t['ink_secondary']}" stroke-width="1.55"/>
      <path d="M 2 24.5 A 21 7 0 0 0 44 24.5" fill="none" stroke="{t['hairline']}" stroke-width="1.15"/>
      <text x="23" y="68" text-anchor="middle" class="diag-label" fill="{t['ink_muted']}">DB</text>
    </g>
  </g>"""

    return wrap_interest_svg(
        p=p,
        t=t,
        idx="01",
        idx_color=t["cobalt"],
        title_en="Full-Stack Self-Hosting &amp; Systems",
        title_zh="自己部署網頁前後端 · 系統架構設計",
        meta="Frontend ↔ Backend · Proxy · Containers",
        aria_title="01 Full-Stack Self-Hosting and System Design",
        aria_desc="Open system topology diagram from Web UI through Edge Proxy to API, Worker, and Database.",
        extra_defs=defs,
        diagram_body=body,
    )


def render_interest_02(theme_name: str) -> str:
    """02: Machine Learning & Deep Learning (400 x 236)."""
    t = THEMES[theme_name]
    p = f"i2-{t['prefix']}"
    defs = f"""    <linearGradient id="{p}-loss-fill" x1="0" y1="30" x2="0" y2="108" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['cobalt']}" stop-opacity="0.20"/>
      <stop offset="100%" stop-color="{t['cobalt']}" stop-opacity="0"/>
    </linearGradient>"""

    layers = [
        [(24, 38), (24, 65), (24, 92)],
        [(84, 24), (84, 51), (84, 79), (84, 106)],
        [(144, 24), (144, 51), (144, 79), (144, 106)],
        [(200, 48), (200, 82)],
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
    edges_passive: list[str] = []
    edges_active: list[str] = []
    for li in range(len(layers) - 1):
        for i, (x1, y1) in enumerate(layers[li]):
            for j, (x2, y2) in enumerate(layers[li + 1]):
                if (li, i, j) in active_edges:
                    edges_active.append(
                        f'      <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
                        f'stroke="{t["teal"]}" stroke-width="1.6" stroke-opacity="0.85" class="synapse-flow"/>'
                    )
                else:
                    edges_passive.append(
                        f'      <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
                        f'stroke="{t["ink_muted"]}" stroke-width="0.9" stroke-opacity="{t["edge_opacity"]}"/>'
                    )

    nodes: list[str] = []
    layer_colors = [t["cobalt"], t["teal"], t["teal"], t["cobalt"]]
    for li, pts in enumerate(layers):
        col = layer_colors[li]
        for x, y in pts:
            nodes.append(
                f'      <circle cx="{x}" cy="{y}" r="5.0" fill="{t["node_fill"]}" '
                f'stroke="{col}" stroke-width="1.8"/>'
            )

    loss_pts = []
    loss_dots = []
    for step in range(0, 33):
        u = step / 32.0
        lx = 248.0 + u * 124.0
        ly = 102.0 - 68.0 * math.exp(-3.4 * u) + 2.0 * math.sin(u * 14.0) * math.exp(-2.2 * u)
        loss_pts.append(f"{lx:.1f},{ly:.1f}")
        if step in (0, 5, 11, 19, 32):
            loss_dots.append((lx, ly, step == 32))
    loss_line_d = "M " + " L ".join(loss_pts)
    loss_area_d = "M 248.0,108.0 L " + " L ".join(loss_pts) + " L 372.0,108.0 Z"

    dot_svg: list[str] = []
    for lx, ly, is_min in loss_dots:
        if is_min:
            dot_svg.append(
                f'      <circle cx="{lx:.1f}" cy="{ly:.1f}" r="7.5" fill="{t["teal"]}" opacity="0.22" class="soft-pulse"/>'
            )
            dot_svg.append(
                f'      <circle cx="{lx:.1f}" cy="{ly:.1f}" r="3.6" fill="{t["teal"]}"/>'
            )
        else:
            dot_svg.append(
                f'      <circle cx="{lx:.1f}" cy="{ly:.1f}" r="2.8" fill="{t["node_fill"]}" '
                f'stroke="{t["cobalt"]}" stroke-width="1.5"/>'
            )

    body = f"""  <g id="{p}-diagram" transform="translate(8, 12)">
    <g id="{p}-nn">
{chr(10).join(edges_passive)}
{chr(10).join(edges_active)}
{chr(10).join(nodes)}
      <text x="24" y="125" text-anchor="middle" class="diag-label" fill="{t['ink_faint']}">x</text>
      <text x="84" y="125" text-anchor="middle" class="diag-label" fill="{t['ink_faint']}">h₁</text>
      <text x="144" y="125" text-anchor="middle" class="diag-label" fill="{t['ink_faint']}">h₂</text>
      <text x="200" y="125" text-anchor="middle" class="diag-label" fill="{t['ink_faint']}">ŷ</text>
    </g>

    <g id="{p}-loss">
      <text x="376" y="18" text-anchor="end" class="math-note" fill="{t['ink_muted']}">θ ← θ − η∇L(θ)</text>
      <line x1="246" y1="28" x2="246" y2="108" stroke="{t['hairline']}" stroke-width="1.25"/>
      <line x1="246" y1="108" x2="376" y2="108" stroke="{t['hairline']}" stroke-width="1.25"/>
      <line x1="246" y1="56" x2="376" y2="56" stroke="{t['hairline_soft']}" stroke-width="1" stroke-dasharray="2.5 4"/>
      <line x1="246" y1="82" x2="376" y2="82" stroke="{t['hairline_soft']}" stroke-width="1" stroke-dasharray="2.5 4"/>
      <path d="{loss_area_d}" fill="url(#{p}-loss-fill)"/>
      <path d="{loss_line_d}" fill="none" stroke="{t['cobalt']}" stroke-width="2.0" stroke-linecap="round" stroke-linejoin="round"/>
{chr(10).join(dot_svg)}
      <text x="246" y="125" class="diag-label" fill="{t['ink_faint']}">L(θ)</text>
      <text x="376" y="125" text-anchor="end" class="diag-label" fill="{t['ink_faint']}">epoch</text>
    </g>
  </g>"""

    return wrap_interest_svg(
        p=p,
        t=t,
        idx="02",
        idx_color=t["teal"],
        title_en="Machine Learning &amp; Deep Learning",
        title_zh="機器學習 · 深度學習與表徵建模",
        meta="Neural Nets · Optimization · Inference",
        aria_title="02 Machine Learning and Deep Learning",
        aria_desc="Four-layer neural network graph paired with a gradient descent loss convergence curve.",
        extra_defs=defs,
        diagram_body=body,
    )


def render_interest_03(theme_name: str) -> str:
    """03: Finance, Econometrics & Time Series (400 x 236)."""
    t = THEMES[theme_name]
    p = f"i3-{t['prefix']}"

    obs_y_offsets = [
        -1.0, -3.5, -2.0, -7.2, -5.4, -3.8, -9.2, -13.0, -11.0, -14.2,
        -11.5, -8.8, -15.2, -19.5, -17.4, -22.2, -20.2, -25.4, -29.5, -26.0,
        -24.0, -29.0, -32.2, -30.5, -36.0, -38.8, -35.0, -40.5, -38.4, -42.0,
    ]
    obs_pts = []
    trend_pts = []
    vol_bars = []
    for idx, dy_val in enumerate(obs_y_offsets):
        tx = 24.0 + idx * 7.8
        ty = 91.0 + dy_val
        obs_pts.append(f"{tx:.1f},{ty:.1f}")
        trend_y = 91.0 - idx * 1.40 - 1.6 * math.sin(idx * 0.35)
        trend_pts.append(f"{tx:.1f},{trend_y:.1f}")
        vol_h = 4.5 + abs(dy_val - (-idx * 1.40)) * 1.55
        vol_bars.append(
            f'      <line x1="{tx:.1f}" y1="109" x2="{tx:.1f}" y2="{109.0 - min(vol_h, 16.0):.1f}" '
            f'stroke="{t["amber"]}" stroke-width="2.0" stroke-opacity="0.38" stroke-linecap="round"/>'
        )
    horizon_x = 24.0 + (len(obs_y_offsets) - 1) * 7.8  # 250.2
    horizon_y = 91.0 + obs_y_offsets[-1]  # 49.0
    obs_path = "M " + " L ".join(obs_pts)
    trend_path = "M " + " L ".join(trend_pts)

    fc_steps = 12
    fc_mean_pts = [f"{horizon_x:.1f},{horizon_y:.1f}"]
    fan95_top = [f"{horizon_x:.1f},{horizon_y:.1f}"]
    fan95_bot = []
    fan80_top = [f"{horizon_x:.1f},{horizon_y:.1f}"]
    fan80_bot = []
    for k in range(1, fc_steps + 1):
        u = k / fc_steps
        fx = horizon_x + u * (372.0 - horizon_x)
        fy = horizon_y - u * 12.5 - 2.0 * math.sin(u * 3.1)
        spread95 = 26.5 * math.sqrt(u)
        spread80 = 15.0 * math.sqrt(u)
        fc_mean_pts.append(f"{fx:.1f},{fy:.1f}")
        fan95_top.append(f"{fx:.1f},{max(24.0, fy - spread95):.1f}")
        fan95_bot.append(f"{fx:.1f},{min(106.0, fy + spread95):.1f}")
        fan80_top.append(f"{fx:.1f},{max(28.0, fy - spread80):.1f}")
        fan80_bot.append(f"{fx:.1f},{min(102.0, fy + spread80):.1f}")
    fan95_poly = " ".join(fan95_top + list(reversed(fan95_bot)))
    fan80_poly = " ".join(fan80_top + list(reversed(fan80_bot)))
    fc_mean_path = "M " + " L ".join(fc_mean_pts)
    fc_end_x, fc_end_y = fc_mean_pts[-1].split(",")

    body = f"""  <g id="{p}-diagram" transform="translate(8, 12)">
    <text x="24" y="18" class="math-note" fill="{t['ink_muted']}">yₜ = α + φyₜ₋₁ + β′xₜ + εₜ</text>

    <!-- Axes & Subtle Grid -->
    <line x1="16" y1="28" x2="16" y2="109" stroke="{t['hairline']}" stroke-width="1.25"/>
    <line x1="16" y1="109" x2="378" y2="109" stroke="{t['hairline']}" stroke-width="1.25"/>
    <line x1="16" y1="52" x2="378" y2="52" stroke="{t['hairline_soft']}" stroke-width="1" stroke-dasharray="2.5 4"/>
    <line x1="16" y1="80" x2="378" y2="80" stroke="{t['hairline_soft']}" stroke-width="1" stroke-dasharray="2.5 4"/>

    <!-- Return / Volatility Ticks -->
{chr(10).join(vol_bars)}

    <!-- Forecast Confidence Fan -->
    <polygon points="{fan95_poly}" fill="{t['cobalt']}" fill-opacity="{t['fan_outer_opacity']}"/>
    <polygon points="{fan80_poly}" fill="{t['cobalt']}" fill-opacity="{t['fan_inner_opacity']}"/>

    <!-- Horizon Marker -->
    <line x1="{horizon_x:.1f}" y1="28" x2="{horizon_x:.1f}" y2="109" stroke="{t['hairline']}" stroke-width="1.2" stroke-dasharray="3.5 3.5"/>
    <text x="{horizon_x:.1f}" y="125" text-anchor="middle" class="diag-label" fill="{t['ink_faint']}">T</text>

    <!-- Trend & Observed Series -->
    <path d="{trend_path}" fill="none" stroke="{t['teal']}" stroke-width="1.45" stroke-opacity="0.72" stroke-linecap="round"/>
    <path d="{obs_path}" fill="none" stroke="{t['cobalt']}" stroke-width="2.0" stroke-linecap="round" stroke-linejoin="round"/>

    <!-- Forecast Mean -->
    <path d="{fc_mean_path}" fill="none" stroke="{t['cobalt']}" stroke-width="1.85" stroke-dasharray="4.5 3.5" stroke-linecap="round"/>
    <circle cx="{fc_end_x}" cy="{fc_end_y}" r="7" fill="{t['cobalt']}" opacity="0.22" class="soft-pulse"/>
    <circle cx="{fc_end_x}" cy="{fc_end_y}" r="3.4" fill="{t['cobalt']}"/>

    <text x="376" y="125" text-anchor="end" class="diag-label" fill="{t['ink_faint']}">t + h</text>
    <text x="368" y="25" text-anchor="end" class="diag-label" fill="{t['cobalt']}">ŷₜ₊ₕ ± CI</text>
  </g>"""

    return wrap_interest_svg(
        p=p,
        t=t,
        idx="03",
        idx_color=t["amber"],
        title_en="Finance, Econometrics &amp; Time Series",
        title_zh="財務金融 · 計量經濟學 · 時間序列分析",
        meta="Asset Pricing · Causal · ARIMA · GARCH",
        aria_title="03 Finance, Econometrics and Time Series Analysis",
        aria_desc="Econometric time series chart with volatility ticks, fitted trend, and multi-band forecast confidence fan.",
        extra_defs="",
        diagram_body=body,
    )


def render_interest_04(theme_name: str) -> str:
    """04: Quantum Computing (400 x 236)."""
    t = THEMES[theme_name]
    p = f"i4-{t['prefix']}"
    defs = f"""    <radialGradient id="{p}-bloch-aura" cx="74" cy="66" r="42" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['violet']}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{t['violet']}" stop-opacity="0"/>
    </radialGradient>
    <marker id="{p}-arr-v" viewBox="0 0 8 8" refX="6" refY="4" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 1 1.5 L 6.5 4 L 1 6.5" fill="none" stroke="{t['violet']}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
    </marker>"""

    body = f"""  <g id="{p}-diagram" transform="translate(8, 12)">
    <!-- Left: 3D Wireframe Bloch Sphere -->
    <g id="{p}-bloch">
      <circle cx="74" cy="66" r="40" fill="url(#{p}-bloch-aura)"/>
      <circle cx="74" cy="66" r="40" fill="none" stroke="{t['ink_secondary']}" stroke-width="1.45" stroke-opacity="0.78"/>
      <path d="M 34 66 A 40 13 0 0 1 114 66" fill="none" stroke="{t['hairline']}" stroke-width="1.1" stroke-dasharray="3 3"/>
      <path d="M 34 66 A 40 13 0 0 0 114 66" fill="none" stroke="{t['ink_muted']}" stroke-width="1.15" stroke-opacity="0.80"/>
      <ellipse cx="74" cy="66" rx="15.5" ry="40" fill="none" stroke="{t['hairline']}" stroke-width="0.95" stroke-dasharray="2.5 3" stroke-opacity="0.72"/>
      <line x1="74" y1="20" x2="74" y2="112" stroke="{t['hairline']}" stroke-width="1.1"/>
      <line x1="30" y1="66" x2="118" y2="66" stroke="{t['hairline']}" stroke-width="1.1"/>
      <line x1="74" y1="66" x2="50" y2="85" stroke="{t['hairline']}" stroke-width="1.1"/>
      <text x="74" y="15" text-anchor="middle" class="diag-label" fill="{t['ink_muted']}">|0⟩</text>
      <text x="74" y="125" text-anchor="middle" class="diag-label" fill="{t['ink_muted']}">|1⟩</text>
      <line x1="74" y1="66" x2="99" y2="41" stroke="{t['violet']}" stroke-width="2.1" stroke-linecap="round" marker-end="url(#{p}-arr-v)"/>
      <circle cx="102" cy="38" r="7" fill="{t['violet']}" opacity="0.25" class="soft-pulse"/>
      <circle cx="102" cy="38" r="3.3" fill="{t['violet']}"/>
      <text x="113" y="36" class="math-note" fill="{t['violet']}">|ψ⟩</text>
    </g>

    <!-- Right: 2-Qubit Bell State Circuit -->
    <g id="{p}-circuit">
      <text x="156" y="51" class="math-note" fill="{t['ink_muted']}">|0⟩</text>
      <line x1="182" y1="47" x2="210" y2="47" stroke="{t['ink_secondary']}" stroke-width="1.5"/>
      <line x1="242" y1="47" x2="368" y2="47" stroke="{t['ink_secondary']}" stroke-width="1.5"/>

      <rect x="210" y="31" width="32" height="32" rx="4" fill="{t['node_fill']}" stroke="{t['violet']}" stroke-width="1.75"/>
      <text x="226" y="51.5" text-anchor="middle" class="math-note" fill="{t['violet']}">H</text>

      <text x="156" y="91" class="math-note" fill="{t['ink_muted']}">|0⟩</text>
      <line x1="182" y1="87" x2="368" y2="87" stroke="{t['ink_secondary']}" stroke-width="1.5"/>

      <!-- CNOT Entanglement -->
      <line x1="290" y1="47" x2="290" y2="97" stroke="{t['cobalt']}" stroke-width="1.75"/>
      <circle cx="290" cy="47" r="4.8" fill="{t['cobalt']}"/>
      <circle cx="290" cy="87" r="10" fill="{t['node_fill']}" stroke="{t['cobalt']}" stroke-width="1.75"/>
      <line x1="280" y1="87" x2="300" y2="87" stroke="{t['cobalt']}" stroke-width="1.65"/>
      <line x1="290" y1="77" x2="290" y2="97" stroke="{t['cobalt']}" stroke-width="1.65"/>

      <!-- Output Entanglement Correlation -->
      <circle cx="344" cy="47" r="3.0" fill="{t['teal']}"/>
      <circle cx="344" cy="87" r="3.0" fill="{t['teal']}"/>
      <line x1="344" y1="50" x2="344" y2="84" stroke="{t['teal']}" stroke-width="1.3" stroke-dasharray="2.5 3" opacity="0.8"/>

      <text x="270" y="123" text-anchor="middle" class="math-note" fill="{t['ink_muted']}">|Φ⁺⟩ = (|00⟩ + |11⟩) / √2</text>
    </g>
  </g>"""

    return wrap_interest_svg(
        p=p,
        t=t,
        idx="04",
        idx_color=t["violet"],
        title_en="Quantum Computing",
        title_zh="量子計算 · 量子電路與演算法探索",
        meta="Qubits · Superposition · Entanglement",
        aria_title="04 Quantum Computing",
        aria_desc="Bloch sphere quantum state vector paired with a two-qubit Bell state quantum circuit.",
        extra_defs=defs,
        diagram_body=body,
    )


def main() -> int:
    boar_layers = load_pixel_boar_layers(BOAR_SVG)
    for theme in ("light", "dark"):
        (ASSETS / f"hero-{theme}.svg").write_text(
            render_hero(theme, boar_layers), encoding="utf-8"
        )
        (ASSETS / f"interest-01-{theme}.svg").write_text(
            render_interest_01(theme), encoding="utf-8"
        )
        (ASSETS / f"interest-02-{theme}.svg").write_text(
            render_interest_02(theme), encoding="utf-8"
        )
        (ASSETS / f"interest-03-{theme}.svg").write_text(
            render_interest_03(theme), encoding="utf-8"
        )
        (ASSETS / f"interest-04-{theme}.svg").write_text(
            render_interest_04(theme), encoding="utf-8"
        )
    print("Generated responsive hero + 4 interest schematic SVGs (light & dark).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
