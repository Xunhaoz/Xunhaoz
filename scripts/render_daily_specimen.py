#!/usr/bin/env python3
"""Render daily cross-disciplinary mathematical/simulation specimen SVGs for Xunhaoz's GitHub Profile.

Zero third-party dependencies (Python 3 stdlib only).
Embeds the canonical Pixel Wild Boar from assets/pixel-boar.svg alongside a daily
specimen spanning Quantum Computing, Time Series, Econometrics, Finance,
Machine Learning, Deep Learning, and System Design.

Updates:
  - assets/daily-specimen-light.svg
  - assets/daily-specimen-dark.svg
  - ?v=<YYYYMMDD> inside <!-- DAILY_SPECIMEN_START --> ... <!-- DAILY_SPECIMEN_END --> in README.md
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import math
import os
import random
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
DEFAULT_BOAR_SVG = ASSETS / "pixel-boar.svg"

MARKER_START = "<!-- DAILY_SPECIMEN_START -->"
MARKER_END = "<!-- DAILY_SPECIMEN_END -->"
VERSION_RE = re.compile(r"(daily-specimen-(?:dark|light)\.svg)(?:\?v=[A-Za-z0-9_-]+)?")

TAIPEI_TZ = dt.timezone(dt.timedelta(hours=8))

FONT_SANS = (
    "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
)
FONT_MONO = (
    "'SF Mono', 'JetBrains Mono', ui-monospace, Menlo, Consolas, monospace"
)

THEMES: dict[str, dict[str, str]] = {
    "light": {
        "prefix": "ds-l",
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
        "node_fill": "#ffffff",
    },
    "dark": {
        "prefix": "ds-d",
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
        "node_fill": "#0d1117",
    },
}


@dataclass(frozen=True)
class Specimen:
    slug: str
    domain: str
    accent_key: str  # "cobalt" | "teal" | "violet" | "amber"
    title: str
    formula: str
    note: str
    plot_fn: Callable[[dict[str, str], random.Random], str]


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


# ---------------------------------------------------------------------------
# Plot helpers — all draw inside local box x in [0, 152], y in [0, 92]
# ---------------------------------------------------------------------------

def _axes(t: dict[str, str], x0: float = 8, y0: float = 8, x1: float = 148, y1: float = 78) -> str:
    return (
        f'    <line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{t["hairline"]}" stroke-width="1.15"/>\n'
        f'    <line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{t["hairline"]}" stroke-width="1.15"/>'
    )


def plot_bell_state(t: dict[str, str], rng: random.Random) -> str:
    """1024-shot noisy Bell state |Φ⁺⟩ measurement histogram."""
    shots = 1024
    counts = [0, 0, 0, 0]
    for _ in range(shots):
        u = rng.random()
        if u < 0.482:
            counts[0] += 1
        elif u < 0.964:
            counts[3] += 1
        elif u < 0.982:
            counts[1] += 1
        else:
            counts[2] += 1
    labels = ["00", "01", "10", "11"]
    probs = [c / shots for c in counts]
    lines = [_axes(t, 10, 12, 146, 74)]
    lines.append(
        f'    <line x1="10" y1="22" x2="146" y2="22" stroke="{t["hairline_soft"]}" '
        f'stroke-width="0.9" stroke-dasharray="2.5 3"/>'
    )
    lines.append(
        f'    <text x="146" y="10" text-anchor="end" class="plot-lbl" fill="{t["ink_faint"]}">1024 shots</text>'
    )
    for i, (lbl, prob) in enumerate(zip(labels, probs)):
        bx = 22 + i * 31
        bh = max(2.5, (prob / 0.56) * 48.0)
        by = 74.0 - bh
        col = t["violet"] if i in (0, 3) else t["ink_faint"]
        op = "0.88" if i in (0, 3) else "0.45"
        lines.append(
            f'    <rect x="{bx}" y="{by:.1f}" width="18" height="{bh:.1f}" rx="2.5" fill="{col}" fill-opacity="{op}"/>'
        )
        lines.append(
            f'    <text x="{bx + 9}" y="87" text-anchor="middle" class="plot-lbl" fill="{t["ink_muted"]}">|{lbl}⟩</text>'
        )
        if i in (0, 3):
            lines.append(
                f'    <text x="{bx + 9}" y="{by - 4:.1f}" text-anchor="middle" class="plot-tiny" fill="{t["violet"]}">{prob*100:.0f}%</text>'
            )
    return "\n".join(lines)


def plot_ar1_process(t: dict[str, str], rng: random.Random) -> str:
    """Real date-seeded AR(1) stationary simulation (φ = 0.78)."""
    phi = 0.78
    n = 44
    vals = [rng.gauss(0, 0.7)]
    for _ in range(n - 1):
        vals.append(phi * vals[-1] + rng.gauss(0, 0.75))
    vmax = max(max(abs(v) for v in vals), 1.8)
    pts = []
    for i, v in enumerate(vals):
        x = 12.0 + (i / (n - 1)) * 134.0
        y = 44.0 - (v / vmax) * 28.0
        pts.append(f"{x:.1f},{y:.1f}")
    path_d = "M " + " L ".join(pts)
    return "\n".join([
        _axes(t, 10, 12, 148, 76),
        f'    <line x1="10" y1="44" x2="148" y2="44" stroke="{t["hairline"]}" stroke-width="0.95" stroke-dasharray="3 3"/>',
        f'    <path d="{path_d}" fill="none" stroke="{t["cobalt"]}" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"/>',
        f'    <text x="148" y="10" text-anchor="end" class="plot-lbl" fill="{t["ink_faint"]}">φ = 0.78</text>',
        f'    <text x="148" y="88" text-anchor="end" class="plot-lbl" fill="{t["ink_faint"]}">t</text>',
    ])


def plot_attention_matrix(t: dict[str, str], rng: random.Random) -> str:
    """4x4 causal/semantic scaled dot-product attention weight matrix."""
    # Generate 4x4 softmax-normalized attention weights
    weights: list[list[float]] = []
    for r in range(4):
        logits = []
        for c in range(4):
            base = 1.6 if r == c else (0.9 if abs(r - c) == 1 else -0.4)
            logits.append(base + rng.uniform(-0.35, 0.35))
        exps = [math.exp(z) for z in logits]
        s = sum(exps)
        weights.append([e / s for e in exps])
    lines = [
        f'    <text x="82" y="10" text-anchor="middle" class="plot-lbl" fill="{t["ink_faint"]}">K₁   K₂   K₃   K₄</text>'
    ]
    cell = 15
    gap = 4
    ox, oy = 44, 16
    for r in range(4):
        lines.append(
            f'    <text x="34" y="{oy + r * (cell + gap) + 11}" text-anchor="end" class="plot-lbl" fill="{t["ink_faint"]}">Q{r+1}</text>'
        )
        for c in range(4):
            w = weights[r][c]
            x = ox + c * (cell + gap)
            y = oy + r * (cell + gap)
            op = min(0.95, max(0.10, w * 1.45))
            lines.append(
                f'    <rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" '
                f'fill="{t["teal"]}" fill-opacity="{op:.2f}" stroke="{t["teal"]}" stroke-opacity="0.35" stroke-width="0.8"/>'
            )
    return "\n".join(lines)


def plot_efficient_frontier(t: dict[str, str], rng: random.Random) -> str:
    """Markowitz efficient frontier + random feasible portfolios + tangency point."""
    lines = [_axes(t, 12, 12, 146, 76)]
    # Random interior portfolios
    for _ in range(28):
        u = rng.uniform(0.15, 0.92)
        min_sigma = 0.22 + 0.55 * (u - 0.35) ** 2
        sigma = min_sigma + rng.uniform(0.05, 0.34)
        if sigma > 0.95:
            continue
        px = 16.0 + sigma * 124.0
        py = 73.0 - u * 56.0
        lines.append(
            f'    <circle cx="{px:.1f}" cy="{py:.1f}" r="1.7" fill="{t["ink_faint"]}" fill-opacity="0.45"/>'
        )
    # Analytical upper frontier branch
    f_pts = []
    for k in range(25):
        u = 0.35 + (k / 24.0) * 0.60
        sigma = 0.20 + 0.95 * (u - 0.35) ** 2
        px = 16.0 + sigma * 124.0
        py = 73.0 - u * 56.0
        f_pts.append(f"{px:.1f},{py:.1f}")
    lines.append(
        f'    <path d="M {" L ".join(f_pts)}" fill="none" stroke="{t["amber"]}" stroke-width="2.0" stroke-linecap="round"/>'
    )
    # Tangency (max Sharpe) point
    u_star = 0.72
    s_star = 0.20 + 0.95 * (u_star - 0.35) ** 2
    tx, ty = 16.0 + s_star * 124.0, 73.0 - u_star * 56.0
    lines.append(f'    <line x1="12" y1="66" x2="{tx + 28:.1f}" y2="{ty - 14:.1f}" stroke="{t["cobalt"]}" stroke-width="1.1" stroke-dasharray="3 3" opacity="0.8"/>')
    lines.append(f'    <circle cx="{tx:.1f}" cy="{ty:.1f}" r="3.6" fill="{t["amber"]}"/>')
    lines.append(f'    <text x="146" y="88" text-anchor="end" class="plot-lbl" fill="{t["ink_faint"]}">σ (risk)</text>')
    lines.append(f'    <text x="16" y="10" class="plot-lbl" fill="{t["ink_faint"]}">E[r]</text>')
    return "\n".join(lines)


def plot_ols_regression(t: dict[str, str], rng: random.Random) -> str:
    """Closed-form OLS regression with scatter observations & residual hairlines."""
    xs = [0.08 + i * 0.058 + rng.uniform(-0.02, 0.02) for i in range(15)]
    ys = [0.18 + 0.68 * x + rng.gauss(0, 0.09) for x in xs]
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    b1 = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    b0 = my - b1 * mx

    def to_xy(x: float, y: float) -> tuple[float, float]:
        return 14.0 + x * 130.0, 74.0 - max(0.02, min(0.98, y)) * 58.0

    lines = [_axes(t, 12, 12, 146, 76)]
    for x, y in zip(xs, ys):
        px, py = to_xy(x, y)
        _, hy = to_xy(x, b0 + b1 * x)
        lines.append(
            f'    <line x1="{px:.1f}" y1="{py:.1f}" x2="{px:.1f}" y2="{hy:.1f}" stroke="{t["hairline"]}" stroke-width="1"/>'
        )
        lines.append(
            f'    <circle cx="{px:.1f}" cy="{py:.1f}" r="2.4" fill="{t["cobalt"]}" fill-opacity="0.85"/>'
        )
    x0p, y0p = to_xy(0.04, b0 + b1 * 0.04)
    x1p, y1p = to_xy(0.96, b0 + b1 * 0.96)
    lines.append(
        f'    <line x1="{x0p:.1f}" y1="{y0p:.1f}" x2="{x1p:.1f}" y2="{y1p:.1f}" stroke="{t["amber"]}" stroke-width="2.0" stroke-linecap="round"/>'
    )
    lines.append(f'    <text x="146" y="10" text-anchor="end" class="plot-lbl" fill="{t["amber"]}">β̂₁={b1:.2f}</text>')
    lines.append(f'    <text x="146" y="88" text-anchor="end" class="plot-lbl" fill="{t["ink_faint"]}">x</text>')
    return "\n".join(lines)


def plot_consistent_hashing(t: dict[str, str], rng: random.Random) -> str:
    """Consistent hashing ring with server nodes and routed keys."""
    cx, cy, r = 78.0, 47.0, 32.0
    node_angles = [0.4, 1.85, 3.2, 4.75, 5.7]
    key_angles = sorted(rng.uniform(0, 2 * math.pi) for _ in range(3))
    lines = [
        f'    <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["hairline"]}" stroke-width="1.4"/>',
        f'    <circle cx="{cx}" cy="{cy}" r="{r - 9}" fill="none" stroke="{t["hairline_soft"]}" stroke-width="0.9" stroke-dasharray="2.5 3"/>',
        f'    <text x="{cx}" y="{cy + 3.5}" text-anchor="middle" class="plot-lbl" fill="{t["ink_faint"]}">2³² ring</text>',
    ]
    for ka in key_angles:
        # Next clockwise node
        next_nodes = [na for na in node_angles if na >= ka]
        target = next_nodes[0] if next_nodes else node_angles[0]
        kx, ky = cx + r * math.cos(ka), cy + r * math.sin(ka)
        nx, ny = cx + r * math.cos(target), cy + r * math.sin(target)
        lines.append(
            f'    <path d="M {kx:.1f} {ky:.1f} A {r} {r} 0 0 1 {nx:.1f} {ny:.1f}" fill="none" stroke="{t["teal"]}" stroke-width="1.9" stroke-opacity="0.8"/>'
        )
        lines.append(f'    <circle cx="{kx:.1f}" cy="{ky:.1f}" r="2.7" fill="{t["teal"]}"/>')
    for na in node_angles:
        nx, ny = cx + r * math.cos(na), cy + r * math.sin(na)
        lines.append(
            f'    <circle cx="{nx:.1f}" cy="{ny:.1f}" r="4.3" fill="{t["node_fill"]}" stroke="{t["cobalt"]}" stroke-width="1.8"/>'
        )
    return "\n".join(lines)


def plot_grover_amplitude(t: dict[str, str], rng: random.Random) -> str:
    """Grover search success probability sin²((2k+1)θ) across iterations k."""
    _ = rng
    n_items = 64
    theta = math.asin(1.0 / math.sqrt(n_items))
    pts = []
    dots = []
    for k in range(0, 12):
        prob = math.sin((2 * k + 1) * theta) ** 2
        px = 14.0 + (k / 11.0) * 130.0
        py = 74.0 - prob * 58.0
        pts.append(f"{px:.1f},{py:.1f}")
        dots.append((px, py, k == 6))
    lines = [
        _axes(t, 12, 12, 146, 76),
        f'    <line x1="12" y1="16" x2="146" y2="16" stroke="{t["hairline_soft"]}" stroke-width="0.9" stroke-dasharray="2.5 3"/>',
        f'    <path d="M {" L ".join(pts)}" fill="none" stroke="{t["violet"]}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>',
    ]
    for px, py, is_peak in dots:
        if is_peak:
            lines.append(f'    <circle cx="{px:.1f}" cy="{py:.1f}" r="4.0" fill="{t["violet"]}"/>')
            lines.append(f'    <text x="{px:.1f}" y="{py - 6:.1f}" text-anchor="middle" class="plot-tiny" fill="{t["violet"]}">k*=6</text>')
        else:
            lines.append(f'    <circle cx="{px:.1f}" cy="{py:.1f}" r="2.0" fill="{t["node_fill"]}" stroke="{t["violet"]}" stroke-width="1.2"/>')
    lines.append(f'    <text x="146" y="88" text-anchor="end" class="plot-lbl" fill="{t["ink_faint"]}">iterations k</text>')
    return "\n".join(lines)


def plot_garch_volatility(t: dict[str, str], rng: random.Random) -> str:
    """GARCH(1,1) return shocks & conditional volatility ±2σₜ envelope."""
    omega, alpha, beta = 0.05, 0.16, 0.78
    sigma2 = 0.55
    n = 40
    rets = []
    sigmas = []
    for i in range(n):
        shock = rng.gauss(0, 1.0)
        if i == 16:
            shock = 2.8  # volatility regime cluster
        r = math.sqrt(sigma2) * shock
        rets.append(r)
        sigmas.append(math.sqrt(sigma2))
        sigma2 = omega + alpha * (r ** 2) + beta * sigma2
    smax = max(max(abs(r) for r in rets), max(sigmas) * 2.1, 2.2)
    top_pts, bot_pts, bars = [], [], []
    for i, (r, s) in enumerate(zip(rets, sigmas)):
        x = 12.0 + (i / (n - 1)) * 134.0
        ry = 45.0 - (r / smax) * 29.0
        top_pts.append(f"{x:.1f},{45.0 - (1.8 * s / smax) * 29.0:.1f}")
        bot_pts.append(f"{x:.1f},{45.0 + (1.8 * s / smax) * 29.0:.1f}")
        bars.append(
            f'    <line x1="{x:.1f}" y1="45" x2="{x:.1f}" y2="{ry:.1f}" stroke="{t["cobalt"]}" stroke-width="1.6" stroke-opacity="0.72"/>'
        )
    poly = " ".join(top_pts + list(reversed(bot_pts)))
    return "\n".join([
        _axes(t, 10, 12, 148, 76),
        f'    <polygon points="{poly}" fill="{t["amber"]}" fill-opacity="0.16"/>',
        f'    <path d="M {" L ".join(top_pts)}" fill="none" stroke="{t["amber"]}" stroke-width="1.35"/>',
        f'    <path d="M {" L ".join(bot_pts)}" fill="none" stroke="{t["amber"]}" stroke-width="1.35"/>',
        *bars,
        f'    <text x="148" y="10" text-anchor="end" class="plot-lbl" fill="{t["amber"]}">±σₜ band</text>',
        f'    <text x="148" y="88" text-anchor="end" class="plot-lbl" fill="{t["ink_faint"]}">t</text>',
    ])


def plot_bias_variance(t: dict[str, str], rng: random.Random) -> str:
    """Analytical Bias², Variance, and Total Error U-curve."""
    _ = rng
    b_pts, v_pts, tot_pts = [], [], []
    opt_xy = (0.0, 0.0)
    min_tot = 1e9
    for k in range(33):
        u = k / 32.0
        bias2 = 0.78 * math.exp(-4.2 * u)
        var = 0.04 + 0.68 * (u ** 2.6)
        tot = bias2 + var + 0.08
        x = 14.0 + u * 130.0
        b_pts.append(f"{x:.1f},{74.0 - bias2 * 60.0:.1f}")
        v_pts.append(f"{x:.1f},{74.0 - var * 60.0:.1f}")
        ty = 74.0 - min(0.95, tot) * 60.0
        tot_pts.append(f"{x:.1f},{ty:.1f}")
        if tot < min_tot:
            min_tot = tot
            opt_xy = (x, ty)
    return "\n".join([
        _axes(t, 12, 12, 146, 76),
        f'    <path d="M {" L ".join(b_pts)}" fill="none" stroke="{t["cobalt"]}" stroke-width="1.3" stroke-dasharray="3 2.5"/>',
        f'    <path d="M {" L ".join(v_pts)}" fill="none" stroke="{t["amber"]}" stroke-width="1.3" stroke-dasharray="3 2.5"/>',
        f'    <path d="M {" L ".join(tot_pts)}" fill="none" stroke="{t["teal"]}" stroke-width="2.1" stroke-linecap="round"/>',
        f'    <line x1="{opt_xy[0]:.1f}" y1="{opt_xy[1]:.1f}" x2="{opt_xy[0]:.1f}" y2="76" stroke="{t["hairline"]}" stroke-width="1" stroke-dasharray="2.5 2.5"/>',
        f'    <circle cx="{opt_xy[0]:.1f}" cy="{opt_xy[1]:.1f}" r="3.4" fill="{t["teal"]}"/>',
        f'    <text x="146" y="88" text-anchor="end" class="plot-lbl" fill="{t["ink_faint"]}">complexity</text>',
    ])


def plot_bs_delta(t: dict[str, str], rng: random.Random) -> str:
    """Analytical Black-Scholes Call Delta Φ(d₁) using math.erf."""
    _ = rng
    sigma = 0.28
    tau = 0.75
    r = 0.04
    pts = []
    atm_xy = (0.0, 0.0)
    for i in range(37):
        spot = 0.55 + (i / 36.0) * 0.90  # S / K in [0.55, 1.45]
        d1 = (math.log(spot) + (r + 0.5 * sigma * sigma) * tau) / (sigma * math.sqrt(tau))
        delta = 0.5 * (1.0 + math.erf(d1 / math.sqrt(2.0)))
        px = 14.0 + (i / 36.0) * 130.0
        py = 74.0 - delta * 58.0
        pts.append(f"{px:.1f},{py:.1f}")
        if abs(spot - 1.0) < 0.02:
            atm_xy = (px, py)
    return "\n".join([
        _axes(t, 12, 12, 146, 76),
        f'    <line x1="12" y1="16" x2="146" y2="16" stroke="{t["hairline_soft"]}" stroke-width="0.9" stroke-dasharray="2.5 3"/>',
        f'    <line x1="{atm_xy[0]:.1f}" y1="16" x2="{atm_xy[0]:.1f}" y2="76" stroke="{t["hairline"]}" stroke-width="1" stroke-dasharray="3 3"/>',
        f'    <path d="M {" L ".join(pts)}" fill="none" stroke="{t["amber"]}" stroke-width="2.1" stroke-linecap="round"/>',
        f'    <circle cx="{atm_xy[0]:.1f}" cy="{atm_xy[1]:.1f}" r="3.4" fill="{t["amber"]}"/>',
        f'    <text x="{atm_xy[0]:.1f}" y="88" text-anchor="middle" class="plot-lbl" fill="{t["ink_faint"]}">K</text>',
        f'    <text x="146" y="10" text-anchor="end" class="plot-lbl" fill="{t["amber"]}">Δ ∈ [0,1]</text>',
    ])


def plot_cosine_annealing(t: dict[str, str], rng: random.Random) -> str:
    """Warmup + Cosine Annealing learning rate schedule."""
    _ = rng
    pts = []
    for i in range(41):
        u = i / 40.0
        if u < 0.15:
            lr = u / 0.15
        else:
            w = (u - 0.15) / 0.85
            lr = 0.08 + 0.92 * 0.5 * (1.0 + math.cos(math.pi * w))
        x = 14.0 + u * 130.0
        y = 74.0 - lr * 56.0
        pts.append(f"{x:.1f},{y:.1f}")
    area_d = "M 14.0,74.0 L " + " L ".join(pts) + " L 144.0,74.0 Z"
    return "\n".join([
        _axes(t, 12, 12, 146, 76),
        f'    <path d="{area_d}" fill="{t["teal"]}" fill-opacity="0.13"/>',
        f'    <path d="M {" L ".join(pts)}" fill="none" stroke="{t["teal"]}" stroke-width="2.0" stroke-linecap="round"/>',
        f'    <text x="16" y="10" class="plot-lbl" fill="{t["ink_faint"]}">ηₜ</text>',
        f'    <text x="146" y="88" text-anchor="end" class="plot-lbl" fill="{t["ink_faint"]}">step</text>',
    ])


def plot_kalman_filter(t: dict[str, str], rng: random.Random) -> str:
    """1D Kalman Filter tracking noisy measurements of a smooth drifting state."""
    n = 28
    true_x, meas_z, est_x = [], [], []
    x_hat, p_var = 0.2, 1.0
    q_var, r_var = 0.04, 0.35
    for i in range(n):
        u = i / (n - 1)
        xt = 0.25 + 0.55 * u + 0.14 * math.sin(u * 2.0 * math.pi)
        zt = xt + rng.gauss(0, 0.13)
        # Predict & Update
        p_pred = p_var + q_var
        k_gain = p_pred / (p_pred + r_var)
        x_hat = x_hat + k_gain * (zt - x_hat)
        p_var = (1.0 - k_gain) * p_pred
        true_x.append(xt)
        meas_z.append(zt)
        est_x.append(x_hat)

    lines = [_axes(t, 10, 12, 148, 76)]
    est_pts = []
    for i, (zt, xh) in enumerate(zip(meas_z, est_x)):
        px = 14.0 + (i / (n - 1)) * 130.0
        zy = 74.0 - max(0.02, min(0.98, zt)) * 58.0
        ey = 74.0 - max(0.02, min(0.98, xh)) * 58.0
        lines.append(f'    <circle cx="{px:.1f}" cy="{zy:.1f}" r="1.9" fill="{t["ink_faint"]}" fill-opacity="0.55"/>')
        est_pts.append(f"{px:.1f},{ey:.1f}")
    lines.append(
        f'    <path d="M {" L ".join(est_pts)}" fill="none" stroke="{t["cobalt"]}" stroke-width="2.0" stroke-linecap="round"/>'
    )
    lines.append(f'    <text x="148" y="10" text-anchor="end" class="plot-lbl" fill="{t["cobalt"]}">filtered x̂ₜ</text>')
    lines.append(f'    <text x="148" y="88" text-anchor="end" class="plot-lbl" fill="{t["ink_faint"]}">t</text>')
    return "\n".join(lines)


def plot_hadamard_superposition(t: dict[str, str], rng: random.Random) -> str:
    """1024-shot Hadamard H|0⟩ measurement split + equal amplitude bars."""
    shots = 1024
    c0 = sum(1 for _ in range(shots) if rng.random() < 0.5)
    p0, p1 = c0 / shots, (shots - c0) / shots
    lines = [
        _axes(t, 12, 12, 146, 74),
        f'    <line x1="12" y1="43" x2="146" y2="43" stroke="{t["hairline"]}" stroke-width="0.95" stroke-dasharray="3 3"/>',
        f'    <text x="146" y="10" text-anchor="end" class="plot-lbl" fill="{t["ink_faint"]}">P = 0.50</text>',
    ]
    for i, (lbl, p) in enumerate([("|0⟩", p0), ("|1⟩", p1)]):
        bx = 38 + i * 54
        bh = p * 60.0
        by = 74.0 - bh
        lines.append(f'    <rect x="{bx}" y="{by:.1f}" width="26" height="{bh:.1f}" rx="3" fill="{t["violet"]}" fill-opacity="0.82"/>')
        lines.append(f'    <text x="{bx + 13}" y="87" text-anchor="middle" class="plot-lbl" fill="{t["ink_muted"]}">{lbl}</text>')
        lines.append(f'    <text x="{bx + 13}" y="{by - 5:.1f}" text-anchor="middle" class="plot-tiny" fill="{t["violet"]}">{p*100:.1f}%</text>')
    return "\n".join(lines)


def plot_acf_decay(t: dict[str, str], rng: random.Random) -> str:
    """AR(1) theoretical + sample ACF geometric decay ρ(k) = φᵏ with 95% CI."""
    phi = 0.72
    lines = [
        _axes(t, 12, 12, 146, 74),
        f'    <line x1="12" y1="62" x2="146" y2="62" stroke="{t["cobalt"]}" stroke-width="1" stroke-dasharray="3 3" opacity="0.65"/>',
        f'    <text x="146" y="10" text-anchor="end" class="plot-lbl" fill="{t["ink_faint"]}">95% CI band</text>',
    ]
    for k in range(1, 11):
        rho = (phi ** k) + rng.uniform(-0.04, 0.04)
        rho = max(0.02, min(0.95, rho))
        x = 22.0 + (k - 1) * 12.8
        y = 74.0 - rho * 58.0
        lines.append(f'    <line x1="{x:.1f}" y1="74" x2="{x:.1f}" y2="{y:.1f}" stroke="{t["amber"]}" stroke-width="2.0" stroke-linecap="round"/>')
        lines.append(f'    <circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="{t["amber"]}"/>')
    lines.append(f'    <text x="146" y="87" text-anchor="end" class="plot-lbl" fill="{t["ink_faint"]}">lag k</text>')
    return "\n".join(lines)


def plot_yield_curve(t: dict[str, str], rng: random.Random) -> str:
    """Nelson-Siegel term structure yield curve across 3M..30Y."""
    _ = rng
    b0, b1, b2, lam = 4.65, -1.35, -0.55, 0.55
    pts = []
    markers = []
    maturities = [0.25, 0.5, 1, 2, 3, 5, 7, 10, 20, 30]
    for i, tau in enumerate(maturities):
        f1 = (1.0 - math.exp(-lam * tau)) / (lam * tau)
        f2 = f1 - math.exp(-lam * tau)
        y_val = b0 + b1 * f1 + b2 * f2
        px = 16.0 + (i / (len(maturities) - 1)) * 126.0
        py = 74.0 - ((y_val - 2.8) / 2.4) * 54.0
        pts.append(f"{px:.1f},{py:.1f}")
        if tau in (0.25, 2, 10, 30):
            markers.append((px, py, f"{int(tau)}Y" if tau >= 1 else "3M"))
    lines = [
        _axes(t, 12, 12, 146, 76),
        f'    <path d="M {" L ".join(pts)}" fill="none" stroke="{t["amber"]}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>',
    ]
    for px, py, lbl in markers:
        lines.append(f'    <circle cx="{px:.1f}" cy="{py:.1f}" r="2.8" fill="{t["node_fill"]}" stroke="{t["amber"]}" stroke-width="1.6"/>')
        lines.append(f'    <text x="{px:.1f}" y="88" text-anchor="middle" class="plot-tiny" fill="{t["ink_faint"]}">{lbl}</text>')
    lines.append(f'    <text x="146" y="10" text-anchor="end" class="plot-lbl" fill="{t["ink_faint"]}">yield %</text>')
    return "\n".join(lines)


def plot_token_bucket(t: dict[str, str], rng: random.Random) -> str:
    """Token Bucket rate limiter level fluctuating under bursty requests."""
    cap = 10.0
    level = 8.0
    pts = []
    n = 34
    for i in range(n):
        level = min(cap, level + 0.85)
        cost = rng.choice([0.0, 0.4, 0.9, 2.4]) if i not in (11, 22) else 4.2
        level = max(0.3, level - cost)
        px = 14.0 + (i / (n - 1)) * 130.0
        py = 74.0 - (level / cap) * 56.0
        pts.append(f"{px:.1f},{py:.1f}")
    area_d = "M 14.0,74.0 L " + " L ".join(pts) + " L 144.0,74.0 Z"
    return "\n".join([
        _axes(t, 12, 12, 146, 76),
        f'    <line x1="12" y1="18" x2="146" y2="18" stroke="{t["teal"]}" stroke-width="1.1" stroke-dasharray="3 3" opacity="0.75"/>',
        f'    <path d="{area_d}" fill="{t["cobalt"]}" fill-opacity="0.14"/>',
        f'    <path d="M {" L ".join(pts)}" fill="none" stroke="{t["cobalt"]}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>',
        f'    <text x="146" y="10" text-anchor="end" class="plot-lbl" fill="{t["teal"]}">burst cap B</text>',
        f'    <text x="146" y="88" text-anchor="end" class="plot-lbl" fill="{t["ink_faint"]}">t</text>',
    ])


SPECIMENS: list[Specimen] = [
    Specimen(
        slug="bell-state",
        domain="QUANTUM",
        accent_key="violet",
        title="Bell State Entanglement",
        formula="|Φ⁺⟩ = (|00⟩ + |11⟩) / √2",
        note="1024-shot readout of entangled qubits",
        plot_fn=plot_bell_state,
    ),
    Specimen(
        slug="ar1-process",
        domain="TIME SERIES",
        accent_key="cobalt",
        title="AR(1) Stationary Process",
        formula="yₜ = φyₜ₋₁ + εₜ,  |φ| < 1",
        note="Stationary series reverting to its mean",
        plot_fn=plot_ar1_process,
    ),
    Specimen(
        slug="scaled-attention",
        domain="DEEP LEARNING",
        accent_key="teal",
        title="Scaled Dot-Product Attention",
        formula="softmax(QKᵀ / √dₖ) V",
        note="√dₖ scaling stabilizes softmax weights",
        plot_fn=plot_attention_matrix,
    ),
    Specimen(
        slug="efficient-frontier",
        domain="FINANCE",
        accent_key="amber",
        title="Markowitz Efficient Frontier",
        formula="min wᵀΣw   s.t.  wᵀμ = μ*",
        note="Minimum risk for each expected return",
        plot_fn=plot_efficient_frontier,
    ),
    Specimen(
        slug="ols-regression",
        domain="ECONOMETRICS",
        accent_key="amber",
        title="Ordinary Least Squares",
        formula="β̂ = (XᵀX)⁻¹ Xᵀy",
        note="Unbiased fit minimizing squared residuals",
        plot_fn=plot_ols_regression,
    ),
    Specimen(
        slug="consistent-hashing",
        domain="SYSTEM DESIGN",
        accent_key="cobalt",
        title="Consistent Hashing Ring",
        formula="node(k) = argmin h(k) ≤ h(n)",
        note="Scaling nodes remaps only adjacent keys",
        plot_fn=plot_consistent_hashing,
    ),
    Specimen(
        slug="grover-search",
        domain="QUANTUM",
        accent_key="violet",
        title="Grover Amplitude Amplification",
        formula="P(k) = sin²((2k + 1)θ)",
        note="O(√N) speedup for unstructured search",
        plot_fn=plot_grover_amplitude,
    ),
    Specimen(
        slug="garch-volatility",
        domain="TIME SERIES",
        accent_key="cobalt",
        title="GARCH(1,1) Volatility",
        formula="σₜ² = ω + αεₜ₋₁² + βσₜ₋₁²",
        note="Models volatility clustering in returns",
        plot_fn=plot_garch_volatility,
    ),
    Specimen(
        slug="bias-variance",
        domain="MACHINE LEARNING",
        accent_key="teal",
        title="Bias–Variance Tradeoff",
        formula="E[err] = Bias² + Var + σ²",
        note="Balancing complexity and generalization",
        plot_fn=plot_bias_variance,
    ),
    Specimen(
        slug="black-scholes-delta",
        domain="FINANCE",
        accent_key="amber",
        title="Black–Scholes Call Delta",
        formula="Δ = ∂C / ∂S = Φ(d₁)",
        note="Call hedge sensitivity to spot price",
        plot_fn=plot_bs_delta,
    ),
    Specimen(
        slug="cosine-annealing",
        domain="DEEP LEARNING",
        accent_key="teal",
        title="Cosine Annealing Schedule",
        formula="ηₜ = ηₘᵢₙ + ½Δη(1 + cos πt/T)",
        note="Smooth learning-rate decay to flat minima",
        plot_fn=plot_cosine_annealing,
    ),
    Specimen(
        slug="kalman-filter",
        domain="TIME SERIES",
        accent_key="cobalt",
        title="Kalman Filter Estimation",
        formula="x̂ₜ|ₜ = x̂ₜ|ₜ₋₁ + Kₜ(zₜ − Hx̂)",
        note="Recursive state tracking from noisy data",
        plot_fn=plot_kalman_filter,
    ),
    Specimen(
        slug="hadamard-superposition",
        domain="QUANTUM",
        accent_key="violet",
        title="Hadamard Superposition",
        formula="H|0⟩ = (|0⟩ + |1⟩) / √2",
        note="Maps a basis state to equal superposition",
        plot_fn=plot_hadamard_superposition,
    ),
    Specimen(
        slug="acf-decay",
        domain="ECONOMETRICS",
        accent_key="amber",
        title="AR(1) ACF Geometric Decay",
        formula="ρ(k) = φᵏ   (lag k ≥ 1)",
        note="Exponential autocorrelation decay by lag",
        plot_fn=plot_acf_decay,
    ),
    Specimen(
        slug="yield-curve",
        domain="FINANCE",
        accent_key="amber",
        title="Nelson–Siegel Yield Curve",
        formula="y(τ) = β₀ + β₁f₁(τ) + β₂f₂(τ)",
        note="Models yield level, slope, and curvature",
        plot_fn=plot_yield_curve,
    ),
    Specimen(
        slug="token-bucket",
        domain="SYSTEM DESIGN",
        accent_key="cobalt",
        title="Token Bucket Rate Limiter",
        formula="bₜ = min(B, bₜ₋₁ + rΔt) − cₜ",
        note="Caps average rate while absorbing bursts",
        plot_fn=plot_token_bucket,
    ),
]


def select_specimen(target_date: dt.date, explicit_index: int | None) -> tuple[int, Specimen]:
    if explicit_index is not None:
        idx = explicit_index % len(SPECIMENS)
    else:
        idx = target_date.toordinal() % len(SPECIMENS)
    return idx, SPECIMENS[idx]


def render_svg(
    theme_name: str,
    target_date: dt.date,
    idx: int,
    specimen: Specimen,
    boar_layers: list[tuple[str, list[dict[str, str]]]],
) -> str:
    """Render frameless, mobile-readable Daily Specimen SVG (520 x 126)."""
    t = THEMES[theme_name]
    p = t["prefix"]
    accent = t[specimen.accent_key]

    # Same deterministic seed for both light and dark themes on the same day
    seed = target_date.toordinal() * 31 + idx * 7
    rng = random.Random(seed)
    plot_markup = specimen.plot_fn(t, rng)

    boar_lines: list[str] = []
    for layer_id, rects in boar_layers:
        safe_id = html.escape(f"{p}-{layer_id}", quote=True)
        boar_lines.append(f'    <g id="{safe_id}">')
        for r in rects:
            boar_lines.append(
                f'      <rect x="{r["x"]}" y="{r["y"]}" '
                f'width="{r["width"]}" height="{r["height"]}" fill="{r["fill"]}"/>'
            )
        boar_lines.append("    </g>")

    counter_str = f"{idx + 1:02d}/{len(SPECIMENS):02d}"
    date_str = target_date.strftime("%Y-%m-%d")
    aria = html.escape(
        f"Daily Specimen {counter_str} ({specimen.domain}): {specimen.title} — {specimen.formula}",
        quote=True,
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="520" height="126" viewBox="0 0 520 126" role="img" aria-label="{aria}">
  <title>Daily Specimen · {html.escape(specimen.title, quote=True)}</title>
  <defs>
    <linearGradient id="{p}-rule" x1="8" y1="0" x2="512" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['hairline']}" stop-opacity="0"/>
      <stop offset="8%" stop-color="{t['hairline']}" stop-opacity="1"/>
      <stop offset="92%" stop-color="{t['hairline']}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t['hairline']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="{p}-vdiv" x1="0" y1="16" x2="0" y2="110" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['hairline']}" stop-opacity="0"/>
      <stop offset="18%" stop-color="{t['hairline']}" stop-opacity="0.9"/>
      <stop offset="82%" stop-color="{t['hairline']}" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="{t['hairline']}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
    .eyebrow {{
      font-family: {FONT_MONO};
      font-size: 10px;
      font-weight: 600;
      letter-spacing: 0.9px;
    }}
    .sp-title {{
      font-family: {FONT_SANS};
      font-size: 16px;
      font-weight: 700;
      letter-spacing: -0.25px;
    }}
    .sp-formula {{
      font-family: {FONT_MONO};
      font-size: 12px;
      font-weight: 600;
    }}
    .sp-note {{
      font-family: {FONT_SANS};
      font-size: 11.5px;
      font-weight: 400;
    }}
    .plot-lbl {{
      font-family: {FONT_MONO};
      font-size: 9.2px;
      font-weight: 500;
    }}
    .plot-tiny {{
      font-family: {FONT_MONO};
      font-size: 8.5px;
      font-weight: 600;
    }}
  </style>

  <!-- Frameless Fading Hairlines -->
  <line x1="8" y1="1.5" x2="512" y2="1.5" stroke="url(#{p}-rule)" stroke-width="1.1"/>
  <line x1="8" y1="124.5" x2="512" y2="124.5" stroke="url(#{p}-rule)" stroke-width="1.1"/>

  <!-- Left: Pixel Wild Boar Study Companion (64x64 crisp integer pixels) -->
  <g id="{p}-boar" transform="translate(8, 31) scale(0.25)" shape-rendering="crispEdges">
{chr(10).join(boar_lines)}
  </g>

  <!-- Middle: Specimen Metadata, Title, Formula & Note -->
  <g id="{p}-copy">
    <circle cx="91" cy="24.5" r="2.8" fill="{accent}"/>
    <text x="100" y="28" class="eyebrow" fill="{t['ink_muted']}">SPECIMEN {counter_str} · <tspan fill="{accent}">{html.escape(specimen.domain, quote=True)}</tspan></text>

    <text x="88" y="53" class="sp-title" fill="{t['ink']}">{html.escape(specimen.title, quote=True)}</text>
    <text x="88" y="77" class="sp-formula" fill="{accent}">{html.escape(specimen.formula, quote=True)}</text>
    <text x="88" y="102" class="sp-note" fill="{t['ink_secondary']}">{html.escape(specimen.note, quote=True)}</text>
  </g>

  <!-- Subtle Vertical Hairline Before Plot -->
  <line x1="346" y1="16" x2="346" y2="110" stroke="url(#{p}-vdiv)" stroke-width="1"/>

  <!-- Right: Live Computed Mathematical / Simulation Plot (152 x 92) -->
  <g id="{p}-plot" transform="translate(354, 17)">
{plot_markup}
  </g>
</svg>
"""


def update_readme_cache_buster(readme_path: Path, version_tag: str) -> bool:
    """Update only ?v=<version_tag> inside DAILY_SPECIMEN_START..END markers."""
    if not readme_path.exists():
        return False
    original = readme_path.read_text(encoding="utf-8")
    start_idx = original.find(MARKER_START)
    end_idx = original.find(MARKER_END)
    if start_idx == -1 or end_idx == -1 or end_idx <= start_idx:
        return False
    section_start = start_idx + len(MARKER_START)
    before = original[:section_start]
    middle = original[section_start:end_idx]
    after = original[end_idx:]
    updated_middle = VERSION_RE.sub(rf"\1?v={version_tag}", middle)
    if updated_middle == middle:
        return False
    tmp_path = readme_path.with_suffix(readme_path.suffix + ".tmp")
    tmp_path.write_text(before + updated_middle + after, encoding="utf-8")
    tmp_path.replace(readme_path)
    return True


def write_github_outputs(values: dict[str, str]) -> None:
    output_file = os.environ.get("GITHUB_OUTPUT")
    if not output_file:
        return
    with open(output_file, "a", encoding="utf-8") as fh:
        for k, v in values.items():
            clean = str(v).replace("\r", " ").replace("\n", " ")
            fh.write(f"{k}={clean}\n")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Render Daily Specimen SVGs.")
    parser.add_argument("--date", default="", help="Target date YYYY-MM-DD (defaults to today in UTC+8)")
    parser.add_argument("--index", type=int, default=None, help="Optional explicit 0-based specimen index")
    parser.add_argument("--out-light", type=Path, default=ASSETS / "daily-specimen-light.svg")
    parser.add_argument("--out-dark", type=Path, default=ASSETS / "daily-specimen-dark.svg")
    parser.add_argument("--boar-svg", type=Path, default=DEFAULT_BOAR_SVG)
    parser.add_argument("--readme", type=Path, default=None)
    parser.add_argument("--write-github-output", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv if argv is not None else sys.argv[1:])
    if args.date:
        target_date = dt.date.fromisoformat(args.date)
    else:
        target_date = dt.datetime.now(TAIPEI_TZ).date()

    idx, specimen = select_specimen(target_date, args.index)
    boar_layers = load_pixel_boar_layers(args.boar_svg)

    light_svg = render_svg("light", target_date, idx, specimen, boar_layers)
    dark_svg = render_svg("dark", target_date, idx, specimen, boar_layers)

    args.out_light.write_text(light_svg, encoding="utf-8")
    args.out_dark.write_text(dark_svg, encoding="utf-8")

    version_tag = target_date.strftime("%Y%m%d")
    if args.index is not None:
        version_tag = f"{version_tag}-{idx + 1:02d}"

    if args.readme is not None:
        update_readme_cache_buster(args.readme, version_tag)

    if args.write_github_output:
        write_github_outputs({
            "date": target_date.isoformat(),
            "slug": specimen.slug,
            "domain": specimen.domain,
            "title": specimen.title,
            "index": f"{idx + 1:02d}/{len(SPECIMENS):02d}",
        })

    print(
        f"Rendered daily specimen [{idx + 1:02d}/{len(SPECIMENS):02d}] "
        f"{specimen.domain} · {specimen.title} ({target_date.isoformat()})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
