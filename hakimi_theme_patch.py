"""Hakimi Star-Orbit Dynamic Theme & File Context Menu for Google Antigravity Desktop.

Zero third-party dependencies required (Python 3.10+ standard library only).
Features:
- Hybrid HiDPI Velvet Night Backdrop + live devicePixelRatio crisp starfield & diamond trellis
- Animated copperplate celestial chart, floating hourglass, swaying pendant, warm lantern & hero astrolabe halo
- Full lightbox / modal / dialog compatibility & clean starry UI surfaces
- Right-click any file link or path in chat to reveal in File Explorer, copy absolute path, or copy filename
- Non-destructive ASAR patching with automatic backup and byte-exact uninstall
"""
import base64
import hashlib
import io
import json
import math
import os
import struct
import sys
import tempfile
from pathlib import Path

BEGIN = b"\n// === HAKIMI_THEME_SKIN_START ===\n"
END = b"\n// === HAKIMI_THEME_SKIN_END ===\n"
STICKER_MARKER = b"HAKIMI_MEME_STICKER_CSS_START"

SCRIPT_DIR = Path(__file__).resolve().parent
ASSETS_DIR = SCRIPT_DIR / "assets"


def load_assets() -> dict:
    """Load pre-encoded WebP assets from ./assets (zero third-party dependencies).
    If a user places a custom <key>.png (e.g. assets/hero.png) and Pillow is installed,
    it will automatically encode the custom PNG to lossless WebP.
    """
    manifest_path = ASSETS_DIR / "manifest.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(f"找不到素材清单：{manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assets = {}
    for key, info in manifest.items():
        custom_png = ASSETS_DIR / f"{key}.png"
        if custom_png.is_file():
            try:
                from PIL import Image
                im = Image.open(custom_png).convert("RGBA")
                max_h = 900 if key == "hero" else 360
                if im.height > max_h:
                    nw = max(1, int(round(im.width * max_h / im.height)))
                    im = im.resize((nw, max_h), Image.Resampling.LANCZOS)
                buf = io.BytesIO()
                im.save(buf, format="WEBP", lossless=(key == "hero"), quality=92, method=4)
                assets[key] = {
                    "w": im.width,
                    "h": im.height,
                    "b64": base64.b64encode(buf.getvalue()).decode("ascii"),
                }
                print(f"已加载自定义图片：assets/{key}.png ({im.width}x{im.height})")
                continue
            except ImportError:
                print(f"[提示] 检测到自定义 assets/{key}.png，但未安装 Pillow（pip install pillow），将继续使用默认 {info['file']}")
        webp_path = ASSETS_DIR / info["file"]
        if not webp_path.is_file():
            raise FileNotFoundError(f"缺少素材文件：{webp_path}")
        assets[key] = {
            "w": int(info["w"]),
            "h": int(info["h"]),
            "b64": base64.b64encode(webp_path.read_bytes()).decode("ascii"),
        }
    return assets


def _star_points(cx: float, cy: float, n_tips: int, r_out: float, r_in: float, rot_deg: float = 0.0) -> str:
    pts = []
    step = 180.0 / n_tips
    for i in range(n_tips * 2):
        ang = math.radians(rot_deg + i * step - 90.0)
        r = r_out if i % 2 == 0 else r_in
        pts.append(f"{cx + r * math.cos(ang):.1f},{cy + r * math.sin(ang):.1f}")
    return " ".join(pts)


def build_celestial_chart_svg() -> str:
    """Exact Xiaoke v10 fine copperplate celestial chart at (704, 460), R=290 (clean open center, no solid moon)."""
    cx, cy, r = 704.0, 460.0, 290.0
    r2, r3, r4 = r * 0.84, r * 0.72, r * 0.46

    outer_parts = [
        f'<circle cx="0" cy="0" r="{r:.1f}" fill="none" stroke="#8f8be8" stroke-opacity="0.46" stroke-width="0.95"/>',
        f'<circle cx="0" cy="0" r="{r-6:.1f}" fill="none" stroke="#8f8be8" stroke-opacity="0.18" stroke-width="0.75"/>',
        f'<circle cx="0" cy="0" r="{r2:.1f}" fill="none" stroke="#8f8be8" stroke-opacity="0.44" stroke-width="0.9"/>',
        f'<circle cx="0" cy="0" r="{r3:.1f}" fill="none" stroke="#8f8be8" stroke-opacity="0.22" stroke-width="0.8"/>',
    ]

    for k in range(72):
        a = 2 * math.pi * k / 72.0
        ln = 14.0 if k % 6 == 0 else 6.0
        outer_parts.append(
            f'<line x1="{r*math.cos(a):.1f}" y1="{r*math.sin(a):.1f}" '
            f'x2="{(r+ln)*math.cos(a):.1f}" y2="{(r+ln)*math.sin(a):.1f}" '
            f'stroke="#edd5a2" stroke-opacity="0.46" stroke-width="0.9"/>'
        )

    for k in range(4):
        a = k * math.pi / 2.0
        sx, sy = (r + 22.0) * math.cos(a), (r + 22.0) * math.sin(a)
        outer_parts.append(
            f'<polygon class="hk-twinkle" style="--dur:{4.5 + k*0.7:.1f}s;--delay:{k*0.6:.1f}s" '
            f'points="{_star_points(sx, sy, 4, 7.2, 2.0)}" fill="#edd5a2" fill-opacity="0.82"/>'
        )

    zodiac_parts = []
    for k in range(12):
        a = 2 * math.pi * k / 12.0
        zodiac_parts.append(
            f'<line x1="{r3*math.cos(a):.1f}" y1="{r3*math.sin(a):.1f}" '
            f'x2="{r2*math.cos(a):.1f}" y2="{r2*math.sin(a):.1f}" '
            f'stroke="#8f8be8" stroke-opacity="0.42" stroke-width="0.85"/>'
        )
        am = a + math.pi / 12.0
        rm = (r2 + r3) / 2.0
        sx, sy = rm * math.cos(am), rm * math.sin(am)
        g = k % 3
        if g == 0:
            zodiac_parts.append(
                f'<polygon points="{_star_points(sx, sy, 4, 7.0, 2.0)}" fill="#edd5a2" fill-opacity="0.46"/>'
            )
        elif g == 1:
            zodiac_parts.append(
                f'<g fill="#edd5a2" fill-opacity="0.44">'
                f'<ellipse cx="{sx:.1f}" cy="{sy+2.0:.1f}" rx="4.0" ry="3.4"/>'
                f'<circle cx="{sx-5.0:.1f}" cy="{sy-2.8:.1f}" r="1.6"/>'
                f'<circle cx="{sx-1.6:.1f}" cy="{sy-5.0:.1f}" r="1.6"/>'
                f'<circle cx="{sx+1.6:.1f}" cy="{sy-5.0:.1f}" r="1.6"/>'
                f'<circle cx="{sx+5.0:.1f}" cy="{sy-2.8:.1f}" r="1.6"/>'
                f'</g>'
            )
        else:
            zodiac_parts.append(
                f'<path d="M {sx+1.5:.1f},{sy-5.6:.1f} A 5.8,5.8 0 1,0 {sx+1.5:.1f},{sy+5.6:.1f} '
                f'A 4.3,4.3 0 1,1 {sx+1.5:.1f},{sy-5.6:.1f} Z" fill="#edd5a2" fill-opacity="0.44"/>'
            )

    inner_dash = (
        f'<g class="hk-spin-ccw-slow">'
        f'<circle cx="0" cy="0" r="{r4:.1f}" fill="none" stroke="#8f8be8" stroke-opacity="0.44" '
        f'stroke-width="0.95" stroke-dasharray="3.2 6.8"/>'
        f'</g>'
    )

    orbits_parts = []
    for idx, (rx, ry, rot, dur, col) in enumerate([
        (r * 0.95, r * 0.36, -18, 44, "#edd5a2"),
        (r * 0.80, r * 0.30, 24, 62, "#e896dc"),
    ]):
        path_d = f"M {-rx:.1f},0 A {rx:.1f},{ry:.1f} 0 1,0 {rx:.1f},0 A {rx:.1f},{ry:.1f} 0 1,0 {-rx:.1f},0"
        orbits_parts.append(
            f'<g transform="rotate({rot})">'
            f'<path d="{path_d}" fill="none" stroke="#8f8be8" stroke-opacity="0.34" stroke-width="0.9" stroke-dasharray="4.5 4.5"/>'
            f'<circle r="4.0" fill="{col}" fill-opacity="0.78">'
            f'  <animateMotion dur="{dur}s" begin="{-idx*17}s" repeatCount="indefinite" path="{path_d}"/>'
            f'</circle>'
            f'</g>'
        )

    # 7-phase moon arc along lower inner chart
    moon_phases = []
    rp = r * 0.60
    for i in range(7):
        a = math.radians(40.0 + i * 16.7)
        mx, my = rp * math.cos(a), rp * math.sin(a)
        rr = 8.0
        f = i / 6.0
        sh = (f * 2.0 - 1.0) * rr * 1.95
        clip_id = f"hk-mp-{i}"
        moon_phases.append(
            f'<defs><clipPath id="{clip_id}"><circle cx="{mx:.1f}" cy="{my:.1f}" r="{rr:.1f}"/></clipPath></defs>'
            f'<g opacity="0.84">'
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{rr:.1f}" fill="#f3e6c8" fill-opacity="0.54"/>'
            f'<circle cx="{mx+sh:.1f}" cy="{my:.1f}" r="{rr:.1f}" fill="#1a1836" clip-path="url(#{clip_id})"/>'
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{rr:.1f}" fill="none" stroke="#f3e6c8" stroke-opacity="0.48" stroke-width="0.85"/>'
            f'</g>'
        )

    # Ringed pink planet on upper-right orbit
    px, py = r * 0.62, -r * 0.42
    ringed_planet = (
        f'<g class="hk-planet-bob" transform="translate({px:.1f}, {py:.1f})">'
        f'<path d="M -25,0 A 25,6.8 0 0,1 25,0" transform="rotate(-14)" fill="none" stroke="#edd5a2" stroke-opacity="0.45" stroke-width="1.2"/>'
        f'<circle cx="0" cy="0" r="11.5" fill="#e896dc" fill-opacity="0.62"/>'
        f'<circle cx="-3.5" cy="-3.5" r="4.8" fill="#ffe6fa" fill-opacity="0.34"/>'
        f'<path d="M 25,0 A 25,6.8 0 0,1 -25,0" transform="rotate(-14)" fill="none" stroke="#edd5a2" stroke-opacity="0.80" stroke-width="1.45"/>'
        f'</g>'
    )

    return (
        f'<g transform="translate({cx:.0f}, {cy:.0f})">'
        f'<g class="hk-spin-cw-ultra">{"".join(outer_parts)}{"".join(zodiac_parts)}</g>'
        f'{inner_dash}'
        f'{"".join(orbits_parts)}'
        f'{"".join(moon_phases)}'
        f'{ringed_planet}'
        f'</g>'
    )


def build_astrolabe_svg_inner() -> str:
    """Original live architectural astrolabe halo centered at (0,0), radius ~310."""
    parts = [
        '<circle cx="0" cy="0" r="222" fill="#8a86dc" fill-opacity="0.10"/>',
        '<circle cx="0" cy="0" r="272" fill="none" stroke="#f4dca8" stroke-opacity="0.62" stroke-width="1.7"/>',
        '<circle cx="0" cy="0" r="294" fill="none" stroke="#98e0f5" stroke-opacity="0.48" stroke-width="2.1" stroke-dasharray="320 70 280 85"/>',
        '<circle cx="0" cy="0" r="318" fill="none" stroke="#eb96de" stroke-opacity="0.42" stroke-width="1.4" stroke-dasharray="420 90 200 70"/>',
        '<circle cx="0" cy="0" r="236" fill="none" stroke="#98e0f5" stroke-opacity="0.38" stroke-width="1.2" stroke-dasharray="280 95"/>',
    ]
    for i in range(72):
        ang = math.radians(i * 5.0)
        px, py = 283 * math.cos(ang), 283 * math.sin(ang)
        dr = 2.3 if i % 3 == 0 else 1.2
        col = "#f4dca8" if i % 2 == 0 else "#98e0f5"
        parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{dr}" fill="{col}" fill-opacity="0.76"/>')

    for i in range(72):
        ang = math.radians(i * 5.0)
        major = (i % 6 == 0)
        mid = (i % 3 == 0) and not major
        r0 = 324
        r1 = 398 if major else (368 if mid else 346)
        col = "#f4dca8" if (major or mid) else "#98e0f5"
        op = 0.72 if major else (0.50 if mid else 0.30)
        sw = 1.7 if major else (1.2 if mid else 0.9)
        parts.append(
            f'<line x1="{r0*math.cos(ang):.1f}" y1="{r0*math.sin(ang):.1f}" '
            f'x2="{r1*math.cos(ang):.1f}" y2="{r1*math.sin(ang):.1f}" '
            f'stroke="{col}" stroke-opacity="{op}" stroke-width="{sw}"/>'
        )
        if major:
            sx, sy = (r1 + 10) * math.cos(ang), (r1 + 10) * math.sin(ang)
            parts.append(f'<polygon points="{_star_points(sx, sy, 4, 7.8, 2.1)}" fill="#f4dca8" fill-opacity="0.86"/>')
    return "".join(parts)


def build_theme_css() -> str:
    return """/* Hakimi Star-Orbit v6.2: 1:1 Xiaoke 2x Velvet Backdrop + Live SVG + Unified Hero Lock */
html.hakimi-theme-on,
html.hakimi-theme-on body {
  background: #100f25 !important;
  background-color: #100f25 !important;
}

#hakimi-theme-stage {
  position: fixed !important;
  z-index: 0 !important;
  pointer-events: none !important;
  overflow: hidden !important;
  container-type: size;
  background: #100f25;
  opacity: 0;
  transition: opacity 0.32s ease;
}
html.hakimi-theme-on #hakimi-theme-stage {
  opacity: 1;
}

/* Smooth velvet base canvas + native HiDPI DPR crisp starfield/trellis canvas */
#hakimi-theme-stage .hk-bg-canvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: center;
  display: block;
  z-index: 0;
}
#hakimi-theme-stage .hk-stars-canvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  display: block;
  z-index: 1;
}

#hakimi-theme-stage .hk-svg-bg,
#hakimi-theme-stage .hk-svg-frame {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  display: block;
}
#hakimi-theme-stage .hk-svg-bg { z-index: 1; }
#hakimi-theme-stage .hk-props-layer {
  position: absolute;
  inset: 0;
  z-index: 2;
}
#hakimi-theme-stage .hk-bokeh-layer {
  position: absolute;
  inset: 0;
  z-index: 4;
  pointer-events: none;
}
/* Soft feather-edged starry reading veil under chat text column (clean velvet tint, zero murkiness) */
#hakimi-theme-stage .hk-reading-veil {
  position: absolute;
  left: 50%;
  top: 16px;
  bottom: 16px;
  width: min(850px, 66cqw);
  transform: translateX(-50%);
  z-index: 4;
  pointer-events: none;
  background: linear-gradient(
    90deg,
    transparent 0%,
    rgba(14, 13, 34, 0.34) 12%,
    rgba(14, 13, 34, 0.44) 50%,
    rgba(14, 13, 34, 0.34) 88%,
    transparent 100%
  );
  -webkit-mask-image: linear-gradient(180deg, transparent 0%, #000 5%, #000 94%, transparent 100%);
  mask-image: linear-gradient(180deg, transparent 0%, #000 5%, #000 94%, transparent 100%);
}
#hakimi-theme-stage .hk-svg-frame { z-index: 5; }

#hakimi-theme-stage .hk-prop {
  position: absolute;
  display: block;
  pointer-events: none;
}

/* Top-left ribbon */
#hakimi-theme-stage .hk-ribbon {
  left: 1.2cqw;
  top: 1.4cqh;
  height: min(19cqh, 13.5cqw);
  width: auto;
  filter: drop-shadow(0 0 8px rgba(146, 144, 236, 0.24));
}

/* Top-right pendant + gentle wind sway */
#hakimi-theme-stage .hk-pendant-wrap {
  position: absolute;
  right: 1.8cqw;
  top: 1.2cqh;
  transform-origin: 50% 0%;
  animation: hk-pendant-sway 6.8s ease-in-out infinite;
  will-change: transform;
}
#hakimi-theme-stage .hk-pendant-cord {
  position: absolute;
  left: 50%;
  top: -1.6cqh;
  width: 1.4px;
  height: 2.2cqh;
  margin-left: -0.7px;
  background: linear-gradient(180deg, rgba(242, 218, 166, 0.55), rgba(242, 218, 166, 0.92));
}
#hakimi-theme-stage .hk-pendant {
  position: relative;
  height: min(23cqh, 15.8cqw);
  width: auto;
  display: block;
  filter: drop-shadow(0 0 9px rgba(232, 150, 220, 0.22));
}

/* Left-middle floating hourglass vignette */
#hakimi-theme-stage .hk-hourglass-unit {
  position: absolute;
  left: 12.8cqw;
  top: 52cqh;
  width: min(21cqh, 14.5cqw);
  height: min(21cqh, 14.5cqw);
  transform: translate(-50%, -50%);
  pointer-events: none;
}
#hakimi-theme-stage .hk-hg-thread {
  position: absolute;
  left: 50%;
  bottom: 100%;
  width: 1px;
  height: min(11cqh, 8cqw);
  margin-left: -0.5px;
  background: linear-gradient(180deg, rgba(237, 213, 162, 0.20), rgba(237, 213, 162, 0.62));
}
#hakimi-theme-stage .hk-hg-anchor-star {
  position: absolute;
  left: 50%;
  bottom: calc(100% + min(11cqh, 8cqw) - 7px);
  width: 14px;
  height: 14px;
  transform: translateX(-50%);
}
#hakimi-theme-stage .hk-hg-glow {
  position: absolute;
  inset: -4%;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(143, 139, 232, 0.16) 0%, rgba(143, 139, 232, 0.04) 48%, transparent 72%);
  animation: hk-aura-breathe 6.0s ease-in-out infinite;
  will-change: opacity, transform;
}
#hakimi-theme-stage .hk-hg-ring {
  position: absolute;
  inset: -10%;
  width: 120%;
  height: 120%;
  overflow: visible;
}
#hakimi-theme-stage .hk-hourglass {
  position: absolute;
  left: 50%;
  top: 50%;
  height: 82%;
  width: auto;
  transform: translate(-50%, -50%);
  animation: hk-hg-float 6.2s ease-in-out infinite;
  filter: drop-shadow(0 0 7px rgba(232, 150, 220, 0.20));
  will-change: transform;
}

/* Bottom-left sleeping starry cat & warm breathing lantern (scaled down clear of composer) */
#hakimi-theme-stage .hk-bl-group {
  position: absolute;
  left: 1.5cqw;
  bottom: 1.8cqh;
  display: flex;
  align-items: flex-end;
  gap: 0.85cqw;
}
#hakimi-theme-stage .hk-cat {
  position: relative;
  height: min(18.2cqh, 12.0cqw);
  width: auto;
  transform-origin: 50% 85%;
  animation: hk-cat-breathe 5.6s ease-in-out infinite;
  filter: drop-shadow(0 0 8px rgba(156, 140, 224, 0.20));
  will-change: transform;
}
#hakimi-theme-stage .hk-lantern-wrap {
  position: relative;
  margin-bottom: 0.25cqh;
}
#hakimi-theme-stage .hk-lantern-glow {
  position: absolute;
  left: 50%;
  top: 56%;
  width: min(16cqh, 11cqw);
  height: min(16cqh, 11cqw);
  transform: translate(-50%, -50%);
  border-radius: 50%;
  background: radial-gradient(circle, rgba(255, 232, 180, 0.30) 0%, rgba(237, 213, 162, 0.09) 45%, transparent 72%);
  animation: hk-lantern-breathe 5.4s ease-in-out infinite;
  will-change: opacity, transform;
}
#hakimi-theme-stage .hk-lantern {
  position: relative;
  height: min(14.2cqh, 9.4cqw);
  width: auto;
  filter: drop-shadow(0 0 7px rgba(244, 216, 156, 0.24));
}

/* Unified Hero Unit (L4): Hero + Back Astrolabe Halo + 3D Prism Satellite Rings share EXACT 714x828 viewBox */
#hakimi-theme-stage .hk-hero-unit {
  position: absolute;
  right: calc(-0.6cqw + 1.2cqw * var(--hk-right-open-p, 0));
  bottom: 0;
  height: min(calc(66cqh - 8cqh * var(--hk-right-open-p, 0)), calc(44cqw - 6cqw * var(--hk-right-open-p, 0)));
  aspect-ratio: 714 / 828;
  z-index: 3;
  overflow: visible;
  transform-origin: 60% 90%;
  animation: hk-hero-float 6.8s ease-in-out infinite;
  will-change: transform;
}
#hakimi-theme-stage .hk-hero-unit > svg,
#hakimi-theme-stage .hk-hero-unit > canvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  display: block;
}
#hakimi-theme-stage .hk-halo-back { z-index: 1; overflow: visible; }
#hakimi-theme-stage .hk-hero {
  z-index: 2;
  filter: saturate(1.09) contrast(1.04) drop-shadow(0 0 10px rgba(232, 150, 220, 0.24));
}
#hakimi-theme-stage .hk-halo-front { z-index: 3; overflow: visible; }

/* Foreground depth bokeh orbs (very subtle, clean) */
#hakimi-theme-stage .hk-bokeh {
  position: absolute;
  border-radius: 50%;
  filter: blur(6px);
  animation: hk-bokeh-drift var(--dur, 12s) ease-in-out var(--delay, 0s) infinite;
  will-change: transform, opacity;
}

/* Smooth GPU Animations */
#hakimi-theme-stage .hk-spin-cw-ultra {
  transform-box: fill-box;
  transform-origin: center;
  animation: hk-rot-cw 260s linear infinite;
}
#hakimi-theme-stage .hk-spin-ccw-slow {
  transform-box: fill-box;
  transform-origin: center;
  animation: hk-rot-ccw 170s linear infinite;
}
#hakimi-theme-stage .hk-spin-cw-mid {
  transform-box: fill-box;
  transform-origin: center;
  animation: hk-rot-cw 95s linear infinite;
}
#hakimi-theme-stage .hk-spin-ccw {
  transform-box: fill-box;
  transform-origin: center;
  animation: hk-rot-ccw 115s linear infinite;
}
#hakimi-theme-stage .hk-twinkle {
  animation: hk-star-twinkle var(--dur, 4.6s) ease-in-out var(--delay, 0s) infinite;
}
#hakimi-theme-stage .hk-planet-bob {
  animation: hk-planet-float 7.5s ease-in-out infinite;
}
#hakimi-theme-stage .hk-orbit-dash {
  animation: hk-dash-flow 15s linear infinite;
}
#hakimi-theme-stage .hk-orbit-sway {
  animation: hk-ring-pulse 7.2s ease-in-out infinite;
}
#hakimi-theme-stage .hk-hero-aura {
  animation: hk-hero-aura-pulse 6.4s ease-in-out infinite;
}
#hakimi-theme-stage .hk-meteor {
  position: absolute;
  top: 22%;
  left: 56%;
  z-index: 2;
  width: 170px;
  height: 1.8px;
  background: linear-gradient(90deg, transparent 0%, rgba(243, 230, 200, 0.72) 72%, #fffaf0 100%);
  border-radius: 999px;
  transform: rotate(-22deg) translate3d(120px, 0, 0);
  opacity: 0;
  animation: hk-meteor-fly 12s ease-in-out 2.2s infinite;
  will-change: transform, opacity;
}

@keyframes hk-rot-cw { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
@keyframes hk-rot-ccw { from { transform: rotate(360deg); } to { transform: rotate(0deg); } }
@keyframes hk-hero-float {
  0%, 100% { transform: translate3d(0, 0px, 0) rotate(0deg); }
  50% { transform: translate3d(0, -6px, 0) rotate(-0.45deg); }
}
@keyframes hk-hg-float {
  0%, 100% { transform: translate(-50%, -50%) translateY(0px) rotate(-0.8deg); }
  50% { transform: translate(-50%, -50%) translateY(-6px) rotate(0.8deg); }
}
@keyframes hk-aura-breathe {
  0%, 100% { opacity: 0.65; transform: scale(0.95); }
  50% { opacity: 1.0; transform: scale(1.06); }
}
@keyframes hk-hero-aura-pulse {
  0%, 100% { opacity: 0.80; }
  50% { opacity: 1.0; }
}
@keyframes hk-cat-breathe {
  0%, 100% { transform: scaleY(1) scaleX(1); }
  50% { transform: scaleY(1.022) scaleX(0.992); }
}
@keyframes hk-pendant-sway {
  0%, 100% { transform: rotate(-2.2deg); }
  50% { transform: rotate(2.2deg); }
}
@keyframes hk-lantern-breathe {
  0%, 100% { opacity: 0.68; transform: translate(-50%, -50%) scale(0.94); }
  50% { opacity: 1.0; transform: translate(-50%, -50%) scale(1.08); }
}
@keyframes hk-star-twinkle {
  0%, 100% { opacity: 0.66; }
  50% { opacity: 1.0; }
}
@keyframes hk-planet-float {
  0%, 100% { opacity: 0.86; }
  50% { opacity: 1.0; }
}
@keyframes hk-bokeh-drift {
  0%, 100% { transform: translate3d(0, 0px, 0) scale(1); opacity: 0.55; }
  50% { transform: translate3d(6px, -14px, 0) scale(1.06); opacity: 0.90; }
}
@keyframes hk-dash-flow {
  from { stroke-dashoffset: 0; }
  to { stroke-dashoffset: -160; }
}
@keyframes hk-ring-pulse {
  0%, 100% { opacity: 0.88; }
  50% { opacity: 1.0; }
}
@keyframes hk-meteor-fly {
  0%, 82% { opacity: 0; transform: rotate(-22deg) translate3d(130px, 0, 0); }
  88% { opacity: 0.92; }
  94% { opacity: 0; transform: rotate(-22deg) translate3d(-240px, 0, 0); }
  100% { opacity: 0; transform: rotate(-22deg) translate3d(-240px, 0, 0); }
}

@media (prefers-reduced-motion: reduce) {
  #hakimi-theme-stage .hk-spin-cw-ultra,
  #hakimi-theme-stage .hk-spin-ccw-slow,
  #hakimi-theme-stage .hk-spin-cw-mid,
  #hakimi-theme-stage .hk-spin-ccw,
  #hakimi-theme-stage .hk-hero-unit,
  #hakimi-theme-stage .hk-hourglass,
  #hakimi-theme-stage .hk-hg-glow,
  #hakimi-theme-stage .hk-cat,
  #hakimi-theme-stage .hk-pendant-wrap,
  #hakimi-theme-stage .hk-lantern-glow,
  #hakimi-theme-stage .hk-twinkle,
  #hakimi-theme-stage .hk-planet-bob,
  #hakimi-theme-stage .hk-orbit-dash,
  #hakimi-theme-stage .hk-orbit-sway,
  #hakimi-theme-stage .hk-hero-aura,
  #hakimi-theme-stage .hk-bokeh,
  #hakimi-theme-stage .hk-meteor {
    animation: none !important;
  }
  #hakimi-theme-stage .hk-meteor { display: none !important; }
}

/* Keep ONLY the main app root layered above stage (NEVER touch position:fixed portals/lightboxes/dialogs!) */
html.hakimi-theme-on [data-hk-app-root="1"] {
  position: relative;
  z-index: 1;
}

/* Transparent main chat stage & fade masks */
html.hakimi-theme-on [data-hk-surface="stage"] {
  background: transparent !important;
  background-color: transparent !important;
}
html.hakimi-theme-on [data-hk-surface="fade"] {
  background: transparent !important;
  background-color: transparent !important;
  background-image: none !important;
}

/* Top bars, tab bars, window controls: unified deep starry-indigo (zero harsh black!) */
html.hakimi-theme-on [data-hk-surface="chrome"] {
  background: rgba(18, 17, 42, 0.94) !important;
  background-color: rgba(18, 17, 42, 0.94) !important;
  border-color: rgba(186, 174, 240, 0.14) !important;
}
html.hakimi-theme-on [data-hk-surface="chrome-btn"] {
  background: transparent !important;
  background-color: transparent !important;
}
html.hakimi-theme-on [data-hk-surface="chrome-btn"]:hover {
  background: rgba(136, 132, 224, 0.24) !important;
}

/* Left sidebar & its sticky section headers / active row: zero harsh black! */
html.hakimi-theme-on [data-hk-surface="sidebar"] {
  background: linear-gradient(180deg, #13122b 0%, #171534 100%) !important;
  background-color: #14132e !important;
  border-right: 1px solid rgba(186, 174, 240, 0.16) !important;
}
html.hakimi-theme-on [data-hk-surface="sidebar-row"] {
  background: rgba(26, 24, 58, 0.56) !important;
  background-color: rgba(26, 24, 58, 0.56) !important;
}
html.hakimi-theme-on [data-hk-surface="sidebar-active"] {
  background: linear-gradient(90deg, rgba(108, 96, 212, 0.44), rgba(146, 108, 216, 0.28)) !important;
  background-color: rgba(104, 92, 206, 0.38) !important;
  border: 1px solid rgba(240, 216, 166, 0.52) !important;
  box-shadow: inset 3px 0 0 rgba(244, 220, 168, 0.85), 0 4px 14px rgba(10, 8, 30, 0.30) !important;
}

/* Right embedded webview/preview pane stays cleanly readable */
html.hakimi-theme-on [data-hk-surface="pane"] {
  background: rgba(17, 16, 40, 0.94) !important;
  background-color: rgba(17, 16, 40, 0.94) !important;
  border-color: rgba(186, 174, 240, 0.16) !important;
}

/* Elevated Composer Box: nebula-violet frosted glass + luminous champagne-gold border */
html.hakimi-theme-on [data-hk-surface="composer"] {
  background: linear-gradient(155deg, rgba(30, 28, 72, 0.86), rgba(20, 18, 50, 0.90)) !important;
  background-color: rgba(26, 24, 62, 0.88) !important;
  backdrop-filter: blur(16px) saturate(1.2);
  border: 1.5px solid rgba(236, 212, 162, 0.52) !important;
  outline: none !important;
  box-shadow:
    0 0 0 1px rgba(156, 148, 244, 0.24),
    0 10px 30px rgba(7, 6, 20, 0.54),
    inset 0 1px 0 rgba(244, 224, 186, 0.18) !important;
  transition: border-color 0.22s ease, box-shadow 0.22s ease;
}
html.hakimi-theme-on [data-hk-surface="composer"]:focus-within {
  border-color: rgba(244, 220, 168, 0.86) !important;
  box-shadow:
    0 0 0 1px rgba(244, 220, 168, 0.30),
    0 0 24px rgba(156, 148, 244, 0.28),
    0 10px 32px rgba(7, 6, 20, 0.60) !important;
}
html.hakimi-theme-on [data-hk-surface="composer"] > div {
  border-color: rgba(186, 174, 240, 0.18) !important;
}

/* Dark floating cards, popovers, queued messages, background-task popups -> starry violet glass */
html.hakimi-theme-on [data-hk-surface="card"] {
  background: rgba(24, 22, 56, 0.88) !important;
  background-color: rgba(24, 22, 56, 0.88) !important;
  border: 1px solid rgba(196, 184, 248, 0.26) !important;
  backdrop-filter: blur(14px) saturate(1.15);
  box-shadow: 0 8px 26px rgba(7, 6, 22, 0.50) !important;
}

/* User message bubble: starry violet-lavender glass */
html.hakimi-theme-on [data-hk-surface="bubble"] {
  background: rgba(46, 42, 98, 0.82) !important;
  background-color: rgba(46, 42, 98, 0.82) !important;
  border: 1px solid rgba(208, 196, 252, 0.36) !important;
  backdrop-filter: blur(10px);
}

/* Top-right toggle pill */
#hakimi-theme-toggle {
  position: fixed;
  top: 5px;
  right: 148px;
  z-index: 99999;
  display: inline-flex;
  align-items: center;
  gap: 4px;
  height: 22px;
  padding: 0 9px;
  border-radius: 999px;
  border: 1px solid rgba(236, 212, 162, 0.34);
  background: rgba(20, 18, 46, 0.68);
  color: rgba(244, 228, 198, 0.90);
  font-size: 11px;
  line-height: 1;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  cursor: pointer;
  opacity: 0.48;
  transition: opacity 0.2s ease, background 0.2s ease, border-color 0.2s ease;
  backdrop-filter: blur(8px);
  user-select: none;
  -webkit-app-region: no-drag;
}
#hakimi-theme-toggle:hover {
  opacity: 1;
  background: rgba(28, 25, 64, 0.94);
  border-color: rgba(244, 220, 168, 0.72);
}

/* Star-Orbit File Context Menu & Toast (always available regardless of theme toggle) */
#hakimi-file-ctxmenu {
  position: fixed;
  z-index: 2147483647;
  min-width: 224px;
  max-width: 340px;
  padding: 6px;
  border-radius: 10px;
  background: rgba(20, 18, 48, 0.96);
  border: 1px solid rgba(236, 212, 162, 0.44);
  box-shadow:
    0 12px 34px rgba(6, 5, 20, 0.68),
    0 0 0 1px rgba(143, 139, 232, 0.18),
    inset 0 1px 0 rgba(244, 224, 186, 0.14);
  backdrop-filter: blur(16px) saturate(1.2);
  color: #f2ecff;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  font-size: 12.5px;
  user-select: none;
  display: none;
}
#hakimi-file-ctxmenu.open {
  display: block;
}
#hakimi-file-ctxmenu .hk-ctx-header {
  padding: 5px 9px 7px;
  margin-bottom: 4px;
  border-bottom: 1px solid rgba(186, 174, 240, 0.16);
  font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
  font-size: 11px;
  color: rgba(237, 213, 162, 0.88);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
#hakimi-file-ctxmenu .hk-ctx-item {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 100%;
  padding: 7px 9px;
  border: none;
  border-radius: 7px;
  background: transparent;
  color: rgba(244, 240, 255, 0.94);
  font-size: 12.5px;
  text-align: left;
  cursor: pointer;
  transition: background 0.14s ease, color 0.14s ease;
}
#hakimi-file-ctxmenu .hk-ctx-item:hover {
  background: rgba(132, 124, 228, 0.28);
  color: #fffaf0;
}
#hakimi-file-ctxmenu .hk-ctx-icon {
  width: 16px;
  text-align: center;
  opacity: 0.92;
  flex-shrink: 0;
}
#hakimi-file-toast {
  position: fixed;
  left: 50%;
  bottom: 26px;
  transform: translateX(-50%) translateY(8px);
  z-index: 2147483647;
  padding: 7px 14px;
  border-radius: 999px;
  background: rgba(22, 20, 54, 0.94);
  border: 1px solid rgba(236, 212, 162, 0.48);
  box-shadow: 0 8px 24px rgba(6, 5, 20, 0.56);
  color: #f6ead2;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  font-size: 12px;
  pointer-events: none;
  opacity: 0;
  transition: opacity 0.18s ease, transform 0.18s ease;
}
#hakimi-file-toast.show {
  opacity: 1;
  transform: translateX(-50%) translateY(0);
}

/* Keep hakimi-meme & agy-meme chat stickers compact like native chat emotes */
img[alt^="hakimi-meme"],
img[alt^="agy-meme"],
img[src*="hakimi-meme/assets/sticker"],
img[src*="agy-meme/assets/sticker"] {
  max-width: 120px !important;
  max-height: 120px !important;
  width: auto !important;
  height: auto !important;
  object-fit: contain !important;
  border-radius: 10px !important;
  display: inline-block !important;
  vertical-align: middle !important;
  margin: 4px 2px !important;
}

html.hakimi-splash-playing #hakimi-theme-stage {
  visibility: hidden !important;
}
/* Hakimi Star-Orbit Magic Circle x Neural HUD Boot Splash */
#hakimi-boot-splash {
  position: fixed !important;
  inset: 0 !important;
  z-index: 2147483640 !important;
  background:
    radial-gradient(circle at 52% 48%, rgba(96, 76, 198, 0.24) 0%, rgba(16, 13, 38, 0.96) 48%, #050510 100%),
    #050510;
  color: #f6ead2;
  font-family: "Segoe UI", "PingFang SC", "Microsoft YaHei", system-ui, sans-serif;
  overflow: hidden;
  contain: strict;
  will-change: opacity, transform;
  cursor: pointer;
  user-select: none;
  opacity: 1;
  transition: opacity 0.6s cubic-bezier(0.22, 1, 0.36, 1), transform 0.6s cubic-bezier(0.22, 1, 0.36, 1);
}
#hakimi-boot-splash.hk-splash-hide {
  opacity: 0;
  transform: scale(1.03);
  pointer-events: none;
}
#hakimi-boot-splash .hk-sp-cv {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  display: block;
  pointer-events: none;
}
/* 四角电影取景框 */
#hakimi-boot-splash .hk-sp-cn {
  position: absolute;
  width: 22px;
  height: 22px;
  border: 0 solid rgba(237, 213, 162, 0.58);
  pointer-events: none;
}
#hakimi-boot-splash .hk-sp-ca { top: 16px; left: 16px; border-top-width: 1.5px; border-left-width: 1.5px; }
#hakimi-boot-splash .hk-sp-cb { top: 16px; right: 16px; border-top-width: 1.5px; border-right-width: 1.5px; }
#hakimi-boot-splash .hk-sp-cc { bottom: 16px; left: 16px; border-bottom-width: 1.5px; border-left-width: 1.5px; }
#hakimi-boot-splash .hk-sp-cd { bottom: 16px; right: 16px; border-bottom-width: 1.5px; border-right-width: 1.5px; }
/* 四周等宽遥测 HUD */
#hakimi-boot-splash .hk-sp-hud {
  position: absolute;
  pointer-events: none;
  margin: 0;
  font-family: "JetBrains Mono", "Cascadia Mono", Consolas, ui-monospace, monospace;
  font-size: 11px;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: rgba(214, 202, 255, 0.78);
  white-space: pre;
}
#hakimi-boot-splash .hk-sp-tl { top: 32px; left: 36px; line-height: 1.9; }
#hakimi-boot-splash .hk-sp-tr { top: 32px; right: 36px; text-align: right; line-height: 1.9; }
#hakimi-boot-splash .hk-sp-k { color: rgba(237, 213, 162, 0.48); }
#hakimi-boot-splash .hk-sp-ok { color: #8dffcf; text-shadow: 0 0 8px rgba(141, 255, 207, 0.55); }
#hakimi-boot-splash .hk-sp-log { bottom: 68px; left: 36px; line-height: 1.95; color: rgba(238, 226, 255, 0.84); }
#hakimi-boot-splash .hk-sp-cur {
  display: inline-block;
  width: 0.55em;
  height: 1em;
  vertical-align: -2px;
  background: #ffd46b;
  margin-left: 3px;
  box-shadow: 0 0 8px #ffd46b;
  animation: hk-sp-blink 0.7s steps(2) infinite;
}
#hakimi-boot-splash .hk-sp-skip { right: 36px; bottom: 72px; color: rgba(237, 213, 162, 0.52); }
/* 底部全宽细光进度条 */
#hakimi-boot-splash .hk-sp-bar {
  position: absolute;
  left: 36px;
  right: 36px;
  bottom: 42px;
  height: 2px;
  background: rgba(184, 156, 255, 0.16);
}
#hakimi-boot-splash .hk-sp-bar i {
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 0%;
  background: linear-gradient(90deg, #8f8be8, #ffd46b, #ff6ad5);
  box-shadow: 0 0 12px rgba(255, 212, 107, 0.85);
}
#hakimi-boot-splash .hk-sp-bar span {
  position: absolute;
  right: 0;
  top: -20px;
  font-family: "JetBrains Mono", "Cascadia Mono", Consolas, monospace;
  font-size: 11px;
  letter-spacing: 0.16em;
  color: rgba(255, 224, 166, 0.85);
}
/* 中央九层星轨魔法阵容器（3层 -> 6层 -> 9层逐阶展开 -> 粒子诞生后旋转消散） */
#hakimi-boot-splash .hk-sp-orbit {
  position: absolute;
  left: 50%;
  top: 50%;
  width: min(460px, 66vmin);
  height: min(460px, 66vmin);
  transform: translate(-50%, -50%) scale(0.70) rotate(-28deg);
  opacity: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: transform 1.2s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.9s ease, filter 0.9s ease;
  pointer-events: none;
}
#hakimi-boot-splash.hk-splash-active .hk-sp-orbit {
  opacity: 1;
  transform: translate(-50%, -50%) scale(1) rotate(0deg);
}
#hakimi-boot-splash.hk-splash-vanish .hk-sp-orbit {
  opacity: 0;
  transform: translate(-50%, -50%) scale(0.26) rotate(260deg);
  transition: transform 2.0s cubic-bezier(0.55, 0.05, 0.68, 0.53), opacity 1.85s ease;
}
#hakimi-boot-splash .hk-sp-svg {
  width: 100%;
  height: 100%;
  overflow: visible;
}
#hakimi-boot-splash .hk-tier > g {
  transform-origin: 180px 180px;
  will-change: transform, opacity;
  transition: opacity 0.9s cubic-bezier(0.16, 1, 0.3, 1), transform 1.15s cubic-bezier(0.16, 1, 0.3, 1);
}
#hakimi-boot-splash .hk-tier-2 > g,
#hakimi-boot-splash .hk-tier-3 > g {
  opacity: 0;
  transform: scale(0.56) rotate(-28deg);
}
#hakimi-boot-splash.hk-splash-t6 .hk-tier-2 > g:nth-child(1) { opacity: 1; transform: scale(1) rotate(0deg); transition-delay: 0s; }
#hakimi-boot-splash.hk-splash-t6 .hk-tier-2 > g:nth-child(2) { opacity: 1; transform: scale(1) rotate(0deg); transition-delay: 0.18s; }
#hakimi-boot-splash.hk-splash-t6 .hk-tier-2 > g:nth-child(3) { opacity: 1; transform: scale(1) rotate(0deg); transition-delay: 0.36s; }
#hakimi-boot-splash.hk-splash-t9 .hk-tier-3 > g:nth-child(1) { opacity: 1; transform: scale(1) rotate(0deg); transition-delay: 0s; }
#hakimi-boot-splash.hk-splash-t9 .hk-tier-3 > g:nth-child(2) { opacity: 1; transform: scale(1) rotate(0deg); transition-delay: 0.18s; }
#hakimi-boot-splash.hk-splash-t9 .hk-tier-3 > g:nth-child(3) { opacity: 1; transform: scale(1) rotate(0deg); transition-delay: 0.36s; }
/* 阶层向外延伸时的金色涟漪光环 */
#hakimi-boot-splash .hk-sp-ripple {
  position: absolute;
  width: 120px;
  height: 120px;
  border-radius: 50%;
  border: 1.5px solid rgba(255, 224, 166, 0.85);
  box-shadow: 0 0 22px rgba(184, 156, 255, 0.7), inset 0 0 14px rgba(255, 159, 214, 0.45);
  opacity: 0;
  pointer-events: none;
}
#hakimi-boot-splash.hk-splash-t6 .hk-sp-ripple-1 { animation: hk-sp-ripple-out 1.15s cubic-bezier(0.16, 1, 0.3, 1) forwards; }
#hakimi-boot-splash.hk-splash-t9 .hk-sp-ripple-2 { animation: hk-sp-ripple-out 1.25s cubic-bezier(0.16, 1, 0.3, 1) forwards; }
@keyframes hk-sp-ripple-out {
  0% { opacity: 0.92; transform: scale(0.55); }
  100% { opacity: 0; transform: scale(4.1); }
}
#hakimi-boot-splash .hk-sp-cw-slow { transform-origin: 180px 180px; animation: hk-sp-spin-cw 26s linear infinite; }
#hakimi-boot-splash .hk-sp-ccw-slow { transform-origin: 180px 180px; animation: hk-sp-spin-ccw 20s linear infinite; }
#hakimi-boot-splash .hk-sp-cw-mid { transform-origin: 180px 180px; animation: hk-sp-spin-cw 15s linear infinite; }
#hakimi-boot-splash .hk-sp-ccw-mid { transform-origin: 180px 180px; animation: hk-sp-spin-ccw 13s linear infinite; }
#hakimi-boot-splash .hk-sp-cw-fast { transform-origin: 180px 180px; animation: hk-sp-spin-cw 9s linear infinite; }
#hakimi-boot-splash .hk-sp-ccw-fast { transform-origin: 180px 180px; animation: hk-sp-spin-ccw 7.5s linear infinite; }
#hakimi-boot-splash .hk-sp-core { transform-origin: 180px 180px; animation: hk-sp-pulse 1.8s ease-in-out infinite; }
#hakimi-boot-splash .hk-sp-ring-text {
  font-size: 8.8px;
  font-weight: 600;
  letter-spacing: 3px;
  fill: #f0d7a2;
  opacity: 0.92;
}
#hakimi-boot-splash .hk-sp-ring-text-inner {
  font-size: 7.8px;
  font-weight: 600;
  letter-spacing: 2.6px;
  fill: #e8b6f2;
  opacity: 0.88;
}
#hakimi-boot-splash .hk-sp-shockwave {
  position: absolute;
  width: 100px;
  height: 100px;
  border-radius: 50%;
  border: 2px solid rgba(255, 224, 166, 0.95);
  box-shadow: 0 0 36px rgba(255, 212, 107, 0.9), inset 0 0 24px rgba(255, 110, 215, 0.6);
  opacity: 0;
  pointer-events: none;
}
#hakimi-boot-splash.hk-splash-ready .hk-sp-shockwave {
  animation: hk-sp-burst 1.1s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}
/* 终幕电影级左侧大标题（致敬 dsh-neural-startup 构图 + 星轨紫金粉配色） */
#hakimi-boot-splash .hk-sp-final {
  position: absolute;
  left: 7.5vw;
  top: 50%;
  transform: translateY(-42%) translateX(-18px);
  opacity: 0;
  pointer-events: none;
  will-change: opacity, transform;
  transition: opacity 0.75s cubic-bezier(0.22, 1, 0.36, 1), transform 0.75s cubic-bezier(0.22, 1, 0.36, 1);
}
#hakimi-boot-splash.hk-splash-ready .hk-sp-final {
  opacity: 1;
  transform: translateY(-48%) translateX(0);
}
#hakimi-boot-splash .hk-sp-t1 {
  font-family: "JetBrains Mono", "Cascadia Mono", Consolas, monospace;
  font-weight: 800;
  color: #fff6e6;
  font-size: clamp(36px, 5vw, 72px);
  letter-spacing: 0.16em;
  line-height: 1.08;
  text-shadow: -2.5px 0 rgba(255, 92, 214, 0.65), 2.5px 0 rgba(143, 139, 232, 0.72), 0 0 26px rgba(255, 212, 107, 0.5);
}
#hakimi-boot-splash .hk-sp-t2 {
  margin-top: 6px;
  font-family: "JetBrains Mono", "Cascadia Mono", Consolas, monospace;
  color: transparent;
  -webkit-text-stroke: 1.1px rgba(237, 213, 162, 0.88);
  font-size: clamp(18px, 2.3vw, 34px);
  letter-spacing: 0.56em;
  font-weight: 700;
  line-height: 1.2;
}
#hakimi-boot-splash .hk-sp-t3 {
  margin-top: 20px;
  color: #f8e8c8;
  font-size: clamp(14px, 1.2vw, 18px);
  letter-spacing: 0.32em;
  text-shadow: 0 0 14px rgba(184, 156, 255, 0.55);
}
#hakimi-boot-splash .hk-sp-t4 {
  margin-top: 16px;
  display: inline-flex;
  gap: 10px;
  align-items: center;
  padding: 6px 14px 6px 12px;
  border: 1px solid rgba(237, 213, 162, 0.55);
  background: rgba(155, 123, 255, 0.12);
  font-family: "JetBrains Mono", "Cascadia Mono", Consolas, monospace;
  font-size: 11px;
  letter-spacing: 0.2em;
  color: #f3e2ff;
  box-shadow: 0 0 16px rgba(184, 156, 255, 0.2);
}
#hakimi-boot-splash .hk-sp-t4 i {
  width: 6px;
  height: 6px;
  background: #ffd46b;
  box-shadow: 0 0 10px #ffd46b;
  transform: rotate(45deg);
}
@media (max-width: 780px) {
  #hakimi-boot-splash.hk-splash-ready .hk-sp-orbit { left: 50%; top: 34%; transform: translate(-50%, -50%) scale(0.8); }
  #hakimi-boot-splash .hk-sp-final { left: 7vw; top: 64%; }
  #hakimi-boot-splash .hk-sp-tr, #hakimi-boot-splash .hk-sp-log { display: none; }
}
@keyframes hk-sp-spin-cw { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
@keyframes hk-sp-spin-ccw { from { transform: rotate(360deg); } to { transform: rotate(0deg); } }
@keyframes hk-sp-pulse {
  0%, 100% { transform: scale(0.90); opacity: 0.85; }
  50% { transform: scale(1.14); opacity: 1; }
}
@keyframes hk-sp-burst {
  0% { opacity: 0.95; transform: scale(0.55); }
  100% { opacity: 0; transform: scale(4.6); }
}
@keyframes hk-sp-blink { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }
"""


def build_inject_js(assets: dict) -> bytes:
    css = build_theme_css()
    chart_svg = build_celestial_chart_svg()
    astrolabe_svg = build_astrolabe_svg_inner()

    # Live twinkling accent stars layered cleanly over the 1:1 Xiaoke backdrop
    twinkle_stars = "".join([
        f'<polygon class="hk-twinkle" style="--dur:{dur}s;--delay:{dl}s" points="{_star_points(x, y, 4, r, r*0.28)}" fill="{col}"/>'
        for x, y, r, dur, dl, col in [
            (250, 118, 7.2, 4.2, 0.2, "#edd5a2"),
            (1065, 195, 7.6, 4.8, 1.4, "#f3e6c8"),
            (1310, 165, 6.2, 5.2, 0.7, "#e896dc"),
            (375, 735, 6.5, 4.6, 1.9, "#edd5a2"),
            (945, 815, 6.8, 5.4, 0.9, "#e896dc"),
            (1485, 310, 7.2, 4.4, 1.1, "#edd5a2"),
            (90, 415, 5.8, 5.0, 2.0, "#f3e6c8"),
        ]
    ])

    bg_svg_markup = (
        '<svg class="hk-svg-bg" viewBox="0 0 1600 1000" preserveAspectRatio="xMidYMid slice">'
        f'{twinkle_stars}'
        f'{chart_svg}'
        '</svg>'
    )

    hg_ring_svg = (
        '<svg class="hk-hg-ring" viewBox="-140 -140 280 280">'
        '<g class="hk-spin-cw-mid">'
        '<circle cx="0" cy="0" r="118" fill="none" stroke="#edd5a2" stroke-opacity="0.48" stroke-width="1.2" stroke-dasharray="3.2 5.8"/>'
        '</g>'
        '<circle cx="0" cy="0" r="96" fill="none" stroke="#8f8be8" stroke-opacity="0.38" stroke-width="1.05"/>'
        f'<polygon class="hk-twinkle" style="--dur:4.0s;--delay:0.4s" points="{_star_points(0, 106, 4, 7.0, 1.9)}" fill="#edd5a2" fill-opacity="0.95"/>'
        f'<polygon class="hk-twinkle" style="--dur:4.2s;--delay:0.2s" points="{_star_points(-124, -34, 4, 6.2, 1.7)}" fill="#f3e6c8" fill-opacity="0.90"/>'
        f'<polygon class="hk-twinkle" style="--dur:5.0s;--delay:1.1s" points="{_star_points(118, 52, 4, 5.2, 1.4)}" fill="#f3e6c8" fill-opacity="0.86"/>'
        f'<polygon class="hk-twinkle" style="--dur:4.6s;--delay:1.8s" points="{_star_points(-82, 122, 4, 4.6, 1.3)}" fill="#edd5a2" fill-opacity="0.84"/>'
        f'<polygon class="hk-twinkle" style="--dur:5.4s;--delay:0.6s" points="{_star_points(102, -98, 4, 4.2, 1.2)}" fill="#e896dc" fill-opacity="0.84"/>'
        '</svg>'
    )

    # L4 Hero Back SVG (exact 714x828 cutout coordinate space -> 100% concentric lock at all aspect ratios!)
    # Includes Xiaoke's signature pink-violet radial aura right behind Hakimi's head!
    hero_back_svg = (
        '<svg class="hk-halo-back" viewBox="0 0 714 828" overflow="visible">'
        '<defs>'
        '  <radialGradient id="hk-hero-pink-glow" cx="50%" cy="50%" r="50%">'
        '    <stop offset="0%" stop-color="#e896dc" stop-opacity="0.52"/>'
        '    <stop offset="46%" stop-color="#e896dc" stop-opacity="0.22"/>'
        '    <stop offset="100%" stop-color="#100f25" stop-opacity="0"/>'
        '  </radialGradient>'
        '  <linearGradient id="hk-prism-orbit" x1="0%" y1="0%" x2="100%" y2="0%">'
        '    <stop offset="0%" stop-color="#96d8ee"/>'
        '    <stop offset="38%" stop-color="#8a8ee8"/>'
        '    <stop offset="72%" stop-color="#e492da"/>'
        '    <stop offset="100%" stop-color="#f2daa6"/>'
        '  </linearGradient>'
        '</defs>'
        '<circle class="hk-hero-aura" cx="380" cy="285" r="360" fill="url(#hk-hero-pink-glow)"/>'
        f'<g transform="translate(380, 285) scale(1.04)"><g class="hk-spin-ccw">{astrolabe_svg}</g></g>'
        '<g transform="translate(392, 470) rotate(-21)" class="hk-orbit-sway">'
        '  <path d="M -360 0 A 360 111 0 0 1 360 0" fill="none" stroke="url(#hk-prism-orbit)" stroke-opacity="0.68" stroke-width="3.2"/>'
        '  <path class="hk-orbit-dash" d="M -402 0 A 402 130 0 0 1 402 0" fill="none" stroke="url(#hk-prism-orbit)" stroke-opacity="0.52" stroke-width="1.9" stroke-dasharray="10 8"/>'
        '  <circle r="4.8" fill="#98e0f5" fill-opacity="0.92">'
        '    <animateMotion dur="14s" repeatCount="indefinite" path="M -360 0 A 360 111 0 0 1 360 0"/>'
        '  </circle>'
        '</g>'
        '</svg>'
    )

    hero_front_svg = (
        '<svg class="hk-halo-front" viewBox="0 0 714 828" overflow="visible">'
        '<defs>'
        '  <linearGradient id="hk-prism-front" x1="0%" y1="0%" x2="100%" y2="0%">'
        '    <stop offset="0%" stop-color="#96d8ee"/>'
        '    <stop offset="40%" stop-color="#9294ee"/>'
        '    <stop offset="72%" stop-color="#eb96de"/>'
        '    <stop offset="100%" stop-color="#f4dca8"/>'
        '  </linearGradient>'
        '</defs>'
        '<g transform="translate(392, 470) rotate(-21)" class="hk-orbit-sway">'
        '  <path d="M 360 0 A 360 111 0 0 1 -360 0" fill="none" stroke="url(#hk-prism-front)" stroke-opacity="0.95" stroke-width="3.4"/>'
        '  <path class="hk-orbit-dash" d="M 402 0 A 402 130 0 0 1 -402 0" fill="none" stroke="url(#hk-prism-front)" stroke-opacity="0.72" stroke-width="2.0" stroke-dasharray="10 8"/>'
        f'  <g><polygon points="{_star_points(0, 0, 4, 11.5, 3.0)}" fill="#fffaf0" fill-opacity="0.98"/>'
        '    <animateMotion dur="14s" repeatCount="indefinite" path="M 360 0 A 360 111 0 0 1 -360 0"/>'
        '  </g>'
        f'  <g><polygon points="{_star_points(0, 0, 4, 8.8, 2.3)}" fill="#f4dca8" fill-opacity="0.94"/>'
        '    <animateMotion dur="19s" begin="-6s" repeatCount="indefinite" path="M 402 0 A 402 130 0 0 1 -402 0"/>'
        '  </g>'
        '</g>'
        '</svg>'
    )

    bokeh_html = (
        '<div class="hk-bokeh-layer">'
        '  <div class="hk-bokeh" style="left:4.5cqw;top:40cqh;width:3.8cqh;height:3.8cqh;background:rgba(143,139,232,0.10);--dur:13s;--delay:0s"></div>'
        '  <div class="hk-bokeh" style="left:62cqw;top:6cqh;width:3.4cqh;height:3.4cqh;background:rgba(143,139,232,0.09);--dur:15s;--delay:2.2s"></div>'
        '  <div class="hk-bokeh" style="left:35cqw;top:92cqh;width:3.0cqh;height:3.0cqh;background:rgba(237,213,162,0.09);--dur:11s;--delay:1.1s"></div>'
        '  <div class="hk-bokeh" style="right:2.5cqw;top:49cqh;width:4.4cqh;height:4.4cqh;background:rgba(232,150,220,0.10);--dur:14s;--delay:3.4s"></div>'
        '  <div class="hk-bokeh" style="right:8cqw;bottom:6cqh;width:4.0cqh;height:4.0cqh;background:rgba(237,213,162,0.09);--dur:12.5s;--delay:0.7s"></div>'
        '</div>'
    )

    frame_svg_markup = (
        '<svg class="hk-svg-frame" xmlns="http://www.w3.org/2000/svg">'
        '<rect x="10" y="10" width="calc(100% - 20px)" height="calc(100% - 20px)" rx="6" fill="none" stroke="#ecd4a2" stroke-opacity="0.44" stroke-width="1.2"/>'
        '<rect x="16" y="16" width="calc(100% - 32px)" height="calc(100% - 32px)" rx="4" fill="none" stroke="#ecd4a2" stroke-opacity="0.22" stroke-width="1"/>'
        '<svg x="2" y="2" width="16" height="16" viewBox="0 0 16 16"><polygon points="8,0 10,6 16,8 10,10 8,16 6,10 0,8 6,6" fill="#edd5a2" fill-opacity="0.88"/></svg>'
        '<svg x="calc(100% - 18px)" y="2" width="16" height="16" viewBox="0 0 16 16"><polygon points="8,0 10,6 16,8 10,10 8,16 6,10 0,8 6,6" fill="#edd5a2" fill-opacity="0.88"/></svg>'
        '<svg x="2" y="calc(100% - 18px)" width="16" height="16" viewBox="0 0 16 16"><polygon points="8,0 10,6 16,8 10,10 8,16 6,10 0,8 6,6" fill="#edd5a2" fill-opacity="0.88"/></svg>'
        '<svg x="calc(100% - 18px)" y="calc(100% - 18px)" width="16" height="16" viewBox="0 0 16 16"><polygon points="8,0 10,6 16,8 10,10 8,16 6,10 0,8 6,6" fill="#edd5a2" fill-opacity="0.88"/></svg>'
        '</svg>'
    )

    hg_anchor_star_svg = (
        '<svg class="hk-hg-anchor-star" viewBox="0 0 16 16">'
        '<polygon points="8,0 10,6 16,8 10,10 8,16 6,10 0,8 6,6" fill="#edd5a2" fill-opacity="0.90"/>'
        '</svg>'
    )

    file_ctx_js = r"""
  let ipcRef = null;
  try { ipcRef = require('electron').ipcRenderer; } catch (_) {}

  function normalizeLocalPath(raw) {
    if (!raw || typeof raw !== 'string') return null;
    let s = raw.trim().replace(/^["'`(<\[{]+|["'`>\]})]+$/g, '');
    if (!s) return null;
    if (/^file:\/\//i.test(s)) {
      try {
        const u = new URL(s);
        let p = decodeURIComponent(u.pathname || '');
        if (/^\/[A-Za-z]:\//.test(p)) p = p.slice(1);
        else if (u.host && /^[A-Za-z]:?$/.test(u.host)) p = u.host.replace(/:?$/, ':') + p;
        s = p;
      } catch (_) {
        s = s.replace(/^file:\/\/\/?/i, '');
        try { s = decodeURIComponent(s); } catch (__) {}
      }
    }
    // Strip hash (#L10-L20), query (?foo), and trailing :line[:col]
    s = s.split('#')[0].split('?')[0].replace(/:\d+(?::\d+)?$/, '').trim();
    if (/^[A-Za-z]:[\\/]/.test(s)) {
      return s.replace(/\//g, '\\').replace(/\\{2,}/g, '\\');
    }
    return null;
  }

  function extractPathFromString(text) {
    if (!text || typeof text !== 'string') return null;
    const t = text.trim();
    if (!t || t.length > 1024) return null;
    const direct = normalizeLocalPath(t);
    if (direct) return direct;
    const mUri = t.match(/file:\/\/\/[^\s"'<>|]+/i);
    if (mUri) {
      const p = normalizeLocalPath(mUri[0]);
      if (p) return p;
    }
    const mWin = t.match(/[A-Za-z]:[\\/][^\r\n"'<>|*?\t]+/);
    if (mWin) {
      const p = normalizeLocalPath(mWin[0].replace(/[.,;:!?)]+$/, ''));
      if (p) return p;
    }
    return null;
  }

  function extractPathFromTarget(target) {
    const attrs = ['href', 'data-path', 'data-filepath', 'data-file-path', 'data-uri', 'data-url', 'title', 'aria-label'];
    let cur = target;
    for (let depth = 0; depth < 7 && cur && cur !== document.body; depth++, cur = cur.parentElement) {
      if (cur.getAttribute) {
        for (const a of attrs) {
          const v = cur.getAttribute(a);
          const p = extractPathFromString(v);
          if (p) return p;
        }
      }
      // Best-effort inspect React props if accessible
      try {
        for (const k of Object.keys(cur)) {
          if (k.startsWith('__reactProps$')) {
            const props = cur[k];
            if (props && typeof props === 'object') {
              for (const pk of ['href', 'path', 'filePath', 'absolutePath', 'uri', 'url', 'title']) {
                const p = extractPathFromString(props[pk]);
                if (p) return p;
              }
            }
          }
        }
      } catch (_) {}
      // Inline code / chip / link text containing an explicit absolute path
      const tag = cur.tagName;
      if (tag === 'CODE' || tag === 'A' || tag === 'BUTTON' || tag === 'SPAN' || tag === 'MARK') {
        const txt = (cur.textContent || '').trim();
        if (txt.length >= 4 && txt.length <= 420 && (txt.includes(':\\') || txt.includes(':/') || /^file:\/\//i.test(txt))) {
          const p = extractPathFromString(txt);
          if (p) return p;
        }
      }
    }
    // Fallback: user selected an explicit path before right-clicking
    try {
      const sel = window.getSelection ? String(window.getSelection()).trim() : '';
      if (sel && sel.length >= 4 && sel.length <= 420) {
        const p = extractPathFromString(sel);
        if (p) return p;
      }
    } catch (_) {}
    return null;
  }

  function toFileUrl(winPath) {
    const norm = winPath.replace(/\\/g, '/').replace(/^\/+/, '');
    const parts = norm.split('/').map((seg, idx) => (idx === 0 && /^[A-Za-z]:$/.test(seg)) ? seg : encodeURIComponent(seg));
    return 'file:///' + parts.join('/');
  }

  let toastTimer = null;
  function showHkToast(msg) {
    let el = document.getElementById('hakimi-file-toast');
    if (!el) {
      el = document.createElement('div');
      el.id = 'hakimi-file-toast';
      document.body.append(el);
    }
    el.textContent = msg;
    el.classList.add('show');
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove('show'), 1800);
  }

  async function copyText(text) {
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(text);
        return true;
      }
    } catch (_) {}
    try {
      const ta = document.createElement('textarea');
      ta.value = text;
      ta.style.cssText = 'position:fixed;left:-9999px;top:-9999px;opacity:0;';
      document.body.append(ta);
      ta.select();
      const ok = document.execCommand('copy');
      ta.remove();
      return ok;
    } catch (_) {
      return false;
    }
  }

  function setupFileContextMenu() {
    if (document.getElementById('hakimi-file-ctxmenu')) return;
    const menu = document.createElement('div');
    menu.id = 'hakimi-file-ctxmenu';
    menu.innerHTML =
      '<div class="hk-ctx-header"></div>' +
      '<button type="button" class="hk-ctx-item" data-act="reveal"><span class="hk-ctx-icon">📂</span><span>在资源管理器中显示</span></button>' +
      '<button type="button" class="hk-ctx-item" data-act="copy-path"><span class="hk-ctx-icon">📋</span><span>复制绝对路径</span></button>' +
      '<button type="button" class="hk-ctx-item" data-act="copy-name"><span class="hk-ctx-icon">📄</span><span>复制文件名</span></button>';
    document.body.append(menu);

    const headerEl = menu.querySelector('.hk-ctx-header');
    let currentPath = null;

    function closeMenu() {
      menu.classList.remove('open');
      currentPath = null;
    }

    menu.addEventListener('click', async (ev) => {
      const btn = ev.target && ev.target.closest ? ev.target.closest('.hk-ctx-item') : null;
      if (!btn || !currentPath) return;
      const act = btn.getAttribute('data-act');
      const targetPath = currentPath;
      closeMenu();
      if (act === 'reveal') {
        if (ipcRef) {
          try {
            await ipcRef.invoke('shell:reveal-in-file-picker', toFileUrl(targetPath));
            showHkToast('✦ 已在资源管理器中打开');
          } catch (err) {
            console.warn('[hakimi-file-ctx] reveal failed:', err);
            showHkToast('打开文件夹失败，已尝试复制路径');
            await copyText(targetPath);
          }
        } else {
          await copyText(targetPath);
          showHkToast('✦ 已复制路径');
        }
      } else if (act === 'copy-path') {
        const ok = await copyText(targetPath);
        showHkToast(ok ? '✦ 已复制绝对路径' : '复制失败');
      } else if (act === 'copy-name') {
        const base = targetPath.split(/[\\/]/).filter(Boolean).pop() || targetPath;
        const ok = await copyText(base);
        showHkToast(ok ? '✦ 已复制文件名：' + base : '复制失败');
      }
    });

    document.addEventListener('contextmenu', (ev) => {
      if (menu.contains(ev.target)) return;
      const filePath = extractPathFromTarget(ev.target);
      if (!filePath) {
        closeMenu();
        return;
      }
      ev.preventDefault();
      ev.stopPropagation();
      currentPath = filePath;
      const base = filePath.split(/[\\/]/).filter(Boolean).pop() || filePath;
      headerEl.textContent = base;
      headerEl.title = filePath;
      menu.classList.add('open');
      const mw = menu.offsetWidth || 236;
      const mh = menu.offsetHeight || 136;
      const x = Math.min(ev.clientX, Math.max(8, window.innerWidth - mw - 10));
      const y = Math.min(ev.clientY, Math.max(8, window.innerHeight - mh - 10));
      menu.style.left = x + 'px';
      menu.style.top = y + 'px';
    }, true);

    document.addEventListener('mousedown', (ev) => {
      if (menu.classList.contains('open') && !menu.contains(ev.target)) closeMenu();
    }, true);
    document.addEventListener('keydown', (ev) => {
      if (ev.key === 'Escape' && menu.classList.contains('open')) closeMenu();
    }, true);
    window.addEventListener('blur', closeMenu);
    window.addEventListener('scroll', closeMenu, true);
  }
"""

    js = f""";(() => {{
  if (window !== window.top || !['localhost','127.0.0.1','[::1]'].includes(location.hostname)) return;
  const STORAGE_KEY = 'hakimi_star_orbit_theme_v5';
  const CSS_TEXT = {json.dumps(css, ensure_ascii=False)};
  const ASSETS = {json.dumps(assets, ensure_ascii=False)};
  const BG_SVG = {json.dumps(bg_svg_markup, ensure_ascii=False)};
  const HG_RING_SVG = {json.dumps(hg_ring_svg, ensure_ascii=False)};
  const HG_ANCHOR_SVG = {json.dumps(hg_anchor_star_svg, ensure_ascii=False)};
  const HERO_BACK_SVG = {json.dumps(hero_back_svg, ensure_ascii=False)};
  const HERO_FRONT_SVG = {json.dumps(hero_front_svg, ensure_ascii=False)};
  const BOKEH_HTML = {json.dumps(bokeh_html, ensure_ascii=False)};
  const FRAME_SVG = {json.dumps(frame_svg_markup, ensure_ascii=False)};

  const SKIP_ROLES = new Set(['dialog','alertdialog','menu','menubar','listbox','tooltip','combobox']);
  const HK_OWN_IDS = new Set(['hakimi-theme-stage','hakimi-theme-toggle','hakimi-file-ctxmenu','hakimi-file-toast','hakimi-boot-splash']);
  let stageEl = null;
  let starsCanvasEl = null;
  let lastStarKey = '';
  const lastStageLayout = {{ left: -1, top: -1, width: -1, height: -1, rightOpenP: -1 }};
  const layoutAnchors = {{
    sidebarEl: null,
    topChromeEl: null,
    mainChatColEl: null,
    rightPanes: [],
    dynamicRightPanes: [],
    separators: [],
  }};
  let geoTrackToken = 0;
  let lastGeoEventTs = 0;

  function mulberry32(seed) {{
    let a = seed >>> 0;
    return function() {{
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    }};
  }}

  function drawStar4(ctx, x, y, r, col, thin = 0.28) {{
    ctx.beginPath();
    for (let k = 0; k < 8; k++) {{
      const ang = (Math.PI / 2) * Math.floor(k / 2) + (k % 2 ? Math.PI / 4 : 0) - Math.PI / 2;
      const rr = (k % 2 === 0) ? r : r * thin;
      const px = x + rr * Math.cos(ang);
      const py = y + rr * Math.sin(ang);
      if (k === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    }}
    ctx.closePath();
    ctx.fillStyle = col;
    ctx.fill();
  }}

  // Native HiDPI DPR renderer for Xiaoke's exact trellis + 2600 Milky-Way stars + 260 micro-stars + 22 4-pt stars + cat constellation + crescent!
  function renderCrispStarfield(stageW, stageH) {{
    if (!starsCanvasEl || stageW < 10 || stageH < 10) return;
    const dpr = Math.min(window.devicePixelRatio || 1, 3);
    const key = stageW + 'x' + stageH + '@' + dpr;
    if (key === lastStarKey) return;
    lastStarKey = key;

    const pw = Math.round(stageW * dpr);
    const ph = Math.round(stageH * dpr);
    starsCanvasEl.width = pw;
    starsCanvasEl.height = ph;

    const ctx = starsCanvasEl.getContext('2d');
    if (!ctx) return;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, pw, ph);

    // Match SVG preserveAspectRatio="xMidYMid slice" (1600x1000 logical space -> exact native DPR pixels!)
    const W = 1600, H = 1000;
    const scale = Math.max(pw / W, ph / H);
    const offX = (pw - W * scale) * 0.5;
    const offY = (ph - H * scale) * 0.5;

    ctx.save();
    ctx.translate(offX, offY);
    ctx.scale(scale, scale);

    // 1. Feather-light 45-deg diamond trellis on offscreen canvas + radial center erase (exact Xiaoke L1!)
    const trCv = document.createElement('canvas');
    trCv.width = pw;
    trCv.height = ph;
    const tctx = trCv.getContext('2d');
    if (tctx) {{
      tctx.translate(offX, offY);
      tctx.scale(scale, scale);
      const step = 70;
      tctx.strokeStyle = 'rgba(143, 139, 232, 0.068)';
      tctx.lineWidth = 0.55 / Math.max(1, scale * 0.55);
      tctx.beginPath();
      for (let k = -H; k <= W + H; k += step) {{
        tctx.moveTo(k, 0); tctx.lineTo(k + H, H);
        tctx.moveTo(k, 0); tctx.lineTo(k - H, H);
      }}
      tctx.stroke();
      tctx.fillStyle = 'rgba(237, 213, 162, 0.13)';
      for (let i = 0; i <= Math.floor(W / step) + 1; i++) {{
        for (let j = 0; j <= Math.floor(H / step) + 1; j++) {{
          for (const [ox, oy] of [[0, 0], [step / 2, step / 2]]) {{
            tctx.beginPath();
            tctx.arc(i * step + ox, j * step + oy, 1.15, 0, Math.PI * 2);
            tctx.fill();
          }}
        }}
      }}
      // Radial center fade-out mask (clean prose zone)
      tctx.globalCompositeOperation = 'destination-out';
      const mg = tctx.createRadialGradient(704, 470, 120, 704, 470, 590);
      mg.addColorStop(0, 'rgba(0,0,0,1)');
      mg.addColorStop(0.42, 'rgba(0,0,0,0.88)');
      mg.addColorStop(1, 'rgba(0,0,0,0)');
      tctx.fillStyle = mg;
      tctx.fillRect(-200, -200, W + 400, H + 400);
      ctx.save();
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.drawImage(trCv, 0, 0);
      ctx.restore();
    }}

    // 2. Full 2,600 crisp Milky-Way stardust particles (exact Xiaoke L2 distribution!)
    const rand = mulberry32(7);
    const gauss = () => {{
      const u = Math.max(1e-7, rand()), v = rand();
      return Math.sqrt(-2.0 * Math.log(u)) * Math.cos(2.0 * Math.PI * v);
    }};
    const ax = 90, ay = 70, bx = 1351, by = 503;
    const dist = Math.hypot(bx - ax, by - ay);
    const ux = (bx - ax) / dist, uy = (by - ay) / dist;
    const nx = -uy, ny = ux;
    const cols = [[243,230,200], [143,139,232], [237,213,162], [232,150,220]];
    const radii = [0.55, 0.65, 0.85, 1.05, 1.4];

    for (let i = 0; i < 2600; i++) {{
      const s = Math.pow(rand(), 0.8);
      const off = gauss() * 55 * (0.6 + 0.6 * Math.sin(s * Math.PI));
      const x = ax + ux * dist * s + nx * off;
      const y = ay + uy * dist * s + ny * off;
      if (x < 0 || x > W || y < 0 || y > H) continue;
      if (x > 430 && x < 1170 && y > 110 && y < 860 && rand() < 0.75) continue;
      const r = radii[Math.floor(rand() * radii.length)];
      const c = cols[Math.floor(rand() * cols.length)];
      const al = (60 + rand() * 140) / 255;
      ctx.fillStyle = `rgba(${{c[0]}},${{c[1]}},${{c[2]}},${{al.toFixed(3)}})`;
      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fill();
    }}

    // 3. 260 scattered crisp micro-stars + 22 jewel-bright 4-point stars
    const sr = [0.65, 0.85, 1.15];
    for (let i = 0; i < 260; i++) {{
      const x = rand() * W, y = rand() * H;
      const r = sr[Math.floor(rand() * sr.length)];
      const al = (75 + rand() * 135) / 255;
      ctx.fillStyle = `rgba(243,230,200,${{al.toFixed(3)}})`;
      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fill();
    }}
    const starCols = ['rgba(237,213,162,0.88)', 'rgba(243,230,200,0.88)', 'rgba(232,150,220,0.86)'];
    for (let i = 0; i < 22; i++) {{
      const x = 40 + rand() * (W - 80);
      const y = 40 + rand() * (H - 80);
      const r = 4.2 + rand() * 5.0;
      drawStar4(ctx, x, y, r, starCols[Math.floor(rand() * starCols.length)], 0.28);
    }}

    // 4. Crisp cat-head constellation (shifted cleanly left of prose!)
    const ox = 195, oy = 152, csc = 0.90;
    const cat = [[0,60],[8,0],[45,38],[95,38],[132,0],[140,60],[125,110],[70,135],[15,110]].map(([x,y]) => [ox + x*csc, oy + y*csc]);
    ctx.strokeStyle = 'rgba(243,230,200,0.47)';
    ctx.lineWidth = 0.95;
    ctx.beginPath();
    cat.forEach(([x, y], idx) => idx === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y));
    ctx.closePath();
    ctx.stroke();
    for (const [x, y] of cat) drawStar4(ctx, x, y, 7.8, 'rgba(243,230,200,0.95)', 0.28);
    drawStar4(ctx, ox + 48*csc, oy + 78*csc, 4.2, 'rgba(237,213,162,0.92)', 0.28);
    drawStar4(ctx, ox + 92*csc, oy + 78*csc, 4.2, 'rgba(237,213,162,0.92)', 0.28);

    // 5. Crisp relocated crescent moon + twin companion stars
    const mc = document.createElement('canvas');
    mc.width = 120; mc.height = 120;
    const mctx = mc.getContext('2d');
    if (mctx) {{
      mctx.fillStyle = 'rgba(243,230,200,0.88)';
      mctx.beginPath(); mctx.arc(60, 60, 22, 0, Math.PI * 2); mctx.fill();
      mctx.globalCompositeOperation = 'destination-out';
      mctx.beginPath(); mctx.arc(70, 50, 19, 0, Math.PI * 2); mctx.fill();
      ctx.drawImage(mc, 1150 - 60, 150 - 60);
    }}
    drawStar4(ctx, 1134, 124, 6.2, 'rgba(237,213,162,0.92)', 0.28);
    drawStar4(ctx, 1168, 174, 4.0, 'rgba(232,150,220,0.88)', 0.28);

    ctx.restore();
  }}

  async function paintCutoutCanvas(canvas, asset) {{
    if (!canvas || !asset) return;
    canvas.width = asset.w;
    canvas.height = asset.h;
    try {{
      const bin = atob(asset.b64);
      const bytes = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
      const bmp = await createImageBitmap(new Blob([bytes], {{ type: 'image/webp' }}));
      const ctx = canvas.getContext('2d');
      if (ctx) {{
        ctx.clearRect(0, 0, asset.w, asset.h);
        ctx.drawImage(bmp, 0, 0);
      }}
    }} catch (e) {{
      console.warn('[hakimi-theme] canvas paint failed:', e);
    }}
  }}

  function parseDarkOpaqueBg(bgStr) {{
    if (!bgStr || bgStr === 'transparent' || bgStr === 'rgba(0, 0, 0, 0)') return false;
    const m = bgStr.match(/rgba?\\((\\d+),\\s*(\\d+),\\s*(\\d+)(?:,\\s*([\\d.]+))?\\)/);
    if (!m) return false;
    const r = +m[1], g = +m[2], b = +m[3], a = m[4] === undefined ? 1 : +m[4];
    return a > 0.72 && r < 58 && g < 58 && b < 68 && (b - r < 14);
  }}

  function isDarkGradientFade(bgImg) {{
    if (!bgImg || bgImg === 'none' || !bgImg.includes('gradient')) return false;
    return /rgb\\(\\s*[0-5]?\\d\\s*,\\s*[0-5]?\\d\\s*,\\s*[0-6]?\\d/.test(bgImg) ||
           /rgba\\(\\s*[0-5]?\\d\\s*,\\s*[0-5]?\\d\\s*,\\s*[0-6]?\\d/.test(bgImg);
  }}

  function isInsideOverlay(el) {{
    let cur = el;
    while (cur && cur !== document.body) {{
      const role = cur.getAttribute && cur.getAttribute('role');
      if (role && SKIP_ROLES.has(role)) return true;
      if (cur.getAttribute && cur.getAttribute('aria-modal') === 'true') return true;
      if (cur.hasAttribute && (
        cur.hasAttribute('data-radix-popper-content-wrapper') ||
        cur.hasAttribute('data-radix-portal') ||
        cur.hasAttribute('data-floating-ui-portal')
      )) return true;
      if (cur.parentElement === document.body && !HK_OWN_IDS.has(cur.id)) {{
        if (cur.getAttribute('data-hk-surface') === 'pane' || isPanelLikeElement(cur)) {{
          cur = cur.parentElement;
          continue;
        }}
        const pos = getComputedStyle(cur).position;
        if (pos === 'fixed') {{
          const r = cur.getBoundingClientRect();
          const vw = window.innerWidth || 1920;
          const vh = window.innerHeight || 1080;
          if (r.height >= vh * 0.40 && r.left >= vw - 2) {{
            cur = cur.parentElement;
            continue;
          }}
          return true;
        }}
      }}
      cur = cur.parentElement;
    }}
    return false;
  }}

  function isFullscreenModal(el, vw, vh) {{
    let cur = el;
    while (cur && cur !== document.body) {{
      const role = cur.getAttribute && cur.getAttribute('role');
      if (role === 'dialog' || role === 'alertdialog' || (cur.getAttribute && cur.getAttribute('aria-modal') === 'true')) {{
        return true;
      }}
      if (cur.parentElement === document.body && !HK_OWN_IDS.has(cur.id)) {{
        const st = getComputedStyle(cur);
        if (st.position === 'fixed') {{
          const r = cur.getBoundingClientRect();
          if (r.width >= vw * 0.5 && r.height >= vh * 0.5) return true;
        }}
      }}
      cur = cur.parentElement;
    }}
    return false;
  }}

  function markAppRoot(vw, vh) {{
    if (!document.body) return;
    const kids = document.body.children;
    for (let i = 0; i < kids.length; i++) {{
      const k = kids[i];
      if (HK_OWN_IDS.has(k.id)) continue;
      const role = k.getAttribute && k.getAttribute('role');
      const isPortal = (role && SKIP_ROLES.has(role)) ||
        k.getAttribute('aria-modal') === 'true' ||
        k.hasAttribute('data-radix-portal') ||
        k.hasAttribute('data-radix-popper-content-wrapper') ||
        k.hasAttribute('data-floating-ui-portal');
      const st = getComputedStyle(k);
      if (isPortal || st.position === 'fixed' || st.position === 'absolute') {{
        if (k.hasAttribute('data-hk-app-root')) k.removeAttribute('data-hk-app-root');
        continue;
      }}
      const r = k.getBoundingClientRect();
      if (k.id === 'root' || k.id === 'app' || (r.width >= vw * 0.7 && r.height >= vh * 0.7)) {{
        if (k.getAttribute('data-hk-app-root') !== '1') k.setAttribute('data-hk-app-root', '1');
      }}
    }}
  }}

  function elementClassName(el) {{
    if (!el) return '';
    if (typeof el.className === 'string') return el.className;
    return el.className && el.className.baseVal ? el.className.baseVal : '';
  }}

  function isPanelLikeElement(el) {{
    if (!el || el.nodeType !== 1) return false;
    if (el.tagName === 'ASIDE') return true;
    if (el.hasAttribute('data-panel') || el.hasAttribute('data-panel-id')) return true;
    const surf = el.getAttribute('data-hk-surface');
    if (surf === 'pane' || surf === 'sidebar') return true;
    const cls = elementClassName(el);
    return /(?:^|[\\s_-])(sidebar|side-bar|pane|panel|drawer|inspector|subagent|right-rail|right-panel)(?:$|[\\s_-])/i.test(cls);
  }}

  function collectLayoutParents(el, maxDepth) {{
    const parents = [];
    let cur = el ? el.parentElement : null;
    let depth = 0;
    while (cur && cur !== document.body && cur !== document.documentElement && depth < maxDepth) {{
      if (!HK_OWN_IDS.has(cur.id) && !(stageEl && stageEl.contains(cur))) parents.push(cur);
      cur = cur.parentElement;
      depth++;
    }}
    return parents;
  }}

  function collectClipAncestors(el) {{
    const clips = [];
    let cur = el ? el.parentElement : null;
    let depth = 0;
    while (cur && cur !== document.body && cur !== document.documentElement && depth < 10) {{
      const st = getComputedStyle(cur);
      if (
        st.overflowX === 'hidden' || st.overflowX === 'clip' ||
        st.overflowY === 'hidden' || st.overflowY === 'clip'
      ) {{
        clips.push(cur);
      }}
      cur = cur.parentElement;
      depth++;
    }}
    return clips;
  }}

  function makeRightPaneEntry(el) {{
    return {{
      el,
      clipChain: collectClipAncestors(el),
      wrappers: collectLayoutParents(el, 2),
    }};
  }}

  function getPaneVisibleLeft(el, clipChain, vw) {{
    if (!el || !el.isConnected) return vw;
    const r = el.getBoundingClientRect();
    if (r.width < 0.5 || r.height < 0.5) return vw;
    let left = r.left;
    let right = r.right;
    let top = r.top;
    let bottom = r.bottom;
    if (clipChain) {{
      for (let i = 0; i < clipChain.length; i++) {{
        const clipEl = clipChain[i];
        if (!clipEl || !clipEl.isConnected) continue;
        const cr = clipEl.getBoundingClientRect();
        if (cr.width <= 0 || cr.height <= 0) return vw;
        if (cr.left > left) left = cr.left;
        if (cr.right < right) right = cr.right;
        if (cr.top > top) top = cr.top;
        if (cr.bottom < bottom) bottom = cr.bottom;
        if (right - left < 0.5 || bottom - top < 0.5) return vw;
      }}
    }}
    if (left >= vw - 0.5 || right <= 0) return vw;
    return left < 0 ? 0 : left;
  }}

  function resolveMainChatCol(sidebarRight, rightPaneLeft, vw, vh) {{
    const inputs = document.body ? document.body.querySelectorAll('textarea, [contenteditable="true"]') : [];
    let mainComp = null;
    let mainLeft = Infinity;
    for (let i = 0; i < inputs.length; i++) {{
      const inp = inputs[i];
      if (HK_OWN_IDS.has(inp.id) || (stageEl && stageEl.contains(inp))) continue;
      if (inp.classList && inp.classList.contains('xterm-helper-textarea')) continue;
      const ir = inp.getBoundingClientRect();
      if (ir.width < 30 || ir.height < 16) continue;
      if (ir.left < mainLeft) {{
        mainLeft = ir.left;
        mainComp = inp;
      }}
    }}
    if (!mainComp || !mainComp.isConnected) return null;
    const maxRight = rightPaneLeft < vw - 1 ? rightPaneLeft + 64 : vw;
    let cur = mainComp;
    let best = null;
    for (let depth = 0; depth < 8 && cur && cur !== document.body; depth++, cur = cur.parentElement) {{
      if (HK_OWN_IDS.has(cur.id) || (stageEl && stageEl.contains(cur))) break;
      const r = cur.getBoundingClientRect();
      if (r.width > vw * 0.9) break;
      if (r.height >= vh * 0.45 && r.width >= 240 && r.left >= sidebarRight - 24 && r.right <= maxRight + 64) {{
        best = cur;
      }}
    }}
    return best;
  }}

  const LAYOUT_TRANSITION_PROPS = new Set([
    'all', 'width', 'min-width', 'max-width', 'flex-basis', 'flex-grow', 'flex',
    'transform', 'left', 'right', 'margin-left', 'margin-right', 'grid-template-columns',
  ]);

  function hasLayoutTransition(st) {{
    if (!st) return false;
    const durRaw = st.transitionDuration || '';
    if (!durRaw || durRaw === '0s') return false;
    const durs = durRaw.split(',');
    const props = (st.transitionProperty || 'all').split(',');
    for (let i = 0; i < props.length; i++) {{
      const prop = (props[i] || '').trim().toLowerCase();
      if (!LAYOUT_TRANSITION_PROPS.has(prop)) continue;
      const rawDur = (durs[i % durs.length] || '').trim().toLowerCase();
      const num = parseFloat(rawDur);
      if (!Number.isFinite(num)) continue;
      const sec = rawDur.endsWith('ms') ? num / 1000 : num;
      if (sec > 0.02) return true;
    }}
    return false;
  }}

  function hasLayoutAnimation(st) {{
    if (!st) return false;
    const nameRaw = st.animationName || '';
    if (!nameRaw || nameRaw === 'none') return false;
    const durRaw = st.animationDuration || '';
    if (!durRaw || durRaw === '0s') return false;
    const durs = durRaw.split(',');
    for (let i = 0; i < durs.length; i++) {{
      const v = parseFloat(durs[i]);
      if (Number.isFinite(v) && v > 0.02) return true;
    }}
    return false;
  }}

  function hasLayoutMotion(st) {{
    return hasLayoutTransition(st) || hasLayoutAnimation(st);
  }}

  function computeRightOpenProgress(vw, rightPaneLeft) {{
    if (rightPaneLeft >= vw - 1) return 0;
    const openW = Math.max(0, vw - rightPaneLeft);
    const refW = Math.min(460, Math.max(260, vw * 0.22));
    return Math.round(Math.min(1, openW / refW) * 1000) / 1000;
  }}

  function isLargeLayoutMutationTarget(el, vh) {{
    if (!el || el.nodeType !== 1) return false;
    const r = el.getBoundingClientRect();
    if (r.height >= vh * 0.35 && r.width >= 80) return true;
    const vw = window.innerWidth || 1920;
    if (r.height >= vh * 0.35 && r.right >= vw - 40 && r.left >= vw * 0.25) return true;
    if (isPanelLikeElement(el) && r.height >= vh * 0.18) return true;
    if (r.height >= vh * 0.30 && r.width >= 40) {{
      let p = el.parentElement;
      for (let depth = 0; depth < 2 && p; depth++, p = p.parentElement) {{
        if (isPanelLikeElement(p)) return true;
      }}
    }}
    return false;
  }}

  function isLayoutSizedTransitionTarget(el, vh) {{
    if (!el || el.nodeType !== 1) return false;
    const r = el.getBoundingClientRect();
    if (r.height >= vh * 0.30 || r.width >= 120) return true;
    const vw = window.innerWidth || 1920;
    if (r.height >= vh * 0.35 && r.right >= vw - 40 && r.left >= vw * 0.25) return true;
    return isPanelLikeElement(el) && (r.height >= vh * 0.18 || r.width >= 160);
  }}

  function isRightPaneCandidate(el, vw, vh) {{
    if (!el || !el.isConnected) return false;
    const sb = layoutAnchors.sidebarEl;
    if (sb && (el === sb || sb.contains(el))) return false;
    const mc = layoutAnchors.mainChatColEl;
    if (mc && (el === mc || el.contains(mc))) return false;
    const surf = el.getAttribute('data-hk-surface');
    if (surf === 'stage' || surf === 'sidebar' || surf === 'chrome' || surf === 'composer' || surf === 'bubble' || surf === 'card') return false;
    const panelLike = isPanelLikeElement(el);
    if (!panelLike && el.querySelector && el.querySelector('[data-hk-surface="composer"], [data-hk-surface="bubble"], [data-hk-surface="card"], textarea:not(.xterm-helper-textarea)')) return false;
    const r = el.getBoundingClientRect();
    if (r.height < vh * 0.35) return false;
    const sbRight = (sb && sb.isConnected) ? Math.round(sb.getBoundingClientRect().right) : (lastStageLayout.left > 0 ? lastStageLayout.left : 0);
    const minRightLeft = Math.max(vw * 0.28, sbRight + 220);
    if (r.left < minRightLeft) return false;
    if (r.width < 80) {{
      return r.right >= vw - 40 && (panelLike || hasLayoutMotion(getComputedStyle(el)) || (el.parentElement && hasLayoutMotion(getComputedStyle(el.parentElement))));
    }}
    return panelLike || surf === 'pane' || Boolean(el.querySelector && el.querySelector('iframe, webview')) || (r.right >= vw - 24 && r.width <= vw * 0.62);
  }}

  function registerGeometryCandidate(el) {{
    if (!el || el.nodeType !== 1 || !document.documentElement.classList.contains('hakimi-theme-on') || !stageEl) return;
    if (HK_OWN_IDS.has(el.id) || stageEl.contains(el)) return;
    const vw = window.innerWidth || 1920;
    const vh = window.innerHeight || 1080;
    if (!isRightPaneCandidate(el, vw, vh)) return;
    const list = layoutAnchors.dynamicRightPanes;
    for (let i = 0; i < list.length; i++) {{
      if (list[i].el === el) {{
        list[i].clipChain = collectClipAncestors(el);
        return;
      }}
    }}
    if (list.length >= 3) list.shift();
    list.push(makeRightPaneEntry(el));
  }}

  function discoverSlidingRightPaneFromChatCol(vw, vh) {{
    if (!document.documentElement.classList.contains('hakimi-theme-on') || !stageEl) return false;
    if (layoutAnchors.rightPanes.length > 0 || layoutAnchors.dynamicRightPanes.length > 0) return false;
    const sbEl = layoutAnchors.sidebarEl;
    const chatCol = layoutAnchors.mainChatColEl;
    if (!chatCol || !chatCol.isConnected || !chatCol.parentElement) return false;
    const seen = new Set();
    const candidates = [];
    const pushCand = (el) => {{
      if (!el || el.nodeType !== 1 || !el.isConnected || seen.has(el)) return;
      if (HK_OWN_IDS.has(el.id) || stageEl.contains(el)) return;
      if (sbEl && (el === sbEl || sbEl.contains(el))) return;
      if (el === chatCol || el.contains(chatCol)) return;
      seen.add(el);
      candidates.push(el);
    }};
    const kids = chatCol.parentElement.children;
    for (let i = 0; i < kids.length; i++) pushCand(kids[i]);
    if (chatCol.parentElement.parentElement && chatCol.parentElement.parentElement !== document.body) {{
      const gkids = chatCol.parentElement.parentElement.children;
      for (let i = 0; i < gkids.length; i++) pushCand(gkids[i]);
    }}
    let found = false;
    const sbRight = (sbEl && sbEl.isConnected) ? Math.round(sbEl.getBoundingClientRect().right) : (lastStageLayout.left > 0 ? lastStageLayout.left : 0);
    const minRightLeft = Math.max(vw * 0.25, sbRight + 220);
    for (let i = 0; i < candidates.length; i++) {{
      const c = candidates[i];
      const r = c.getBoundingClientRect();
      if (r.height >= vh * 0.35 && r.right >= vw - 40 && r.left >= minRightLeft) {{
        const list = layoutAnchors.dynamicRightPanes;
        if (!list.some((item) => item.el === c)) {{
          if (list.length >= 3) list.shift();
          list.push(makeRightPaneEntry(c));
        }}
        found = true;
      }}
    }}
    return found;
  }}

  function syncStageGeometry(runStarfield) {{
    if (!document.documentElement.classList.contains('hakimi-theme-on') || !stageEl) return false;
    const vw = window.innerWidth || 1920;
    const vh = window.innerHeight || 1080;

    let stageLeft = 0;
    const sidebarEl = layoutAnchors.sidebarEl;
    if (sidebarEl && sidebarEl.isConnected) {{
      const sr = sidebarEl.getBoundingClientRect();
      if (sr.width >= 1 && sr.height >= 1) stageLeft = Math.max(0, Math.round(sr.right));
      else layoutAnchors.sidebarEl = null;
    }}

    let stageTop = 34;
    const topChromeEl = layoutAnchors.topChromeEl;
    if (topChromeEl && topChromeEl.isConnected) {{
      const tr = topChromeEl.getBoundingClientRect();
      if (tr.height >= 20 && tr.bottom <= 150) stageTop = Math.max(24, Math.round(tr.bottom));
    }}

    let rightPaneLeft = vw;
    const roots = layoutAnchors.rightPanes;
    for (let i = 0; i < roots.length; i++) {{
      const entry = roots[i];
      if (!entry || !entry.el || !entry.el.isConnected) continue;
      const left = getPaneVisibleLeft(entry.el, entry.clipChain, vw);
      if (left < rightPaneLeft) rightPaneLeft = left;
    }}
    const dynamicRoots = layoutAnchors.dynamicRightPanes;
    let dynWrite = 0;
    for (let i = 0; i < dynamicRoots.length; i++) {{
      const entry = dynamicRoots[i];
      if (!entry || !entry.el || !entry.el.isConnected) continue;
      dynamicRoots[dynWrite++] = entry;
      const left = getPaneVisibleLeft(entry.el, entry.clipChain, vw);
      if (left < rightPaneLeft) rightPaneLeft = left;
    }}
    dynamicRoots.length = dynWrite;

    const seps = layoutAnchors.separators;
    for (let i = 0; i < seps.length; i++) {{
      const sep = seps[i];
      if (!sep || !sep.isConnected) continue;
      const sr = sep.getBoundingClientRect();
      if (sr.width >= 1 && sr.width <= 20 && sr.height >= vh * 0.40 && sr.left < rightPaneLeft) {{
        rightPaneLeft = sr.left;
      }}
    }}
    rightPaneLeft = Math.min(vw, Math.max(0, Math.round(rightPaneLeft)));

    const stageW = Math.max(300, rightPaneLeft - stageLeft);
    const stageH = Math.max(300, vh - stageTop);
    const rightOpen = rightPaneLeft < vw - 1;
    const rightOpenP = computeRightOpenProgress(vw, rightPaneLeft);
    const changed = (
      stageLeft !== lastStageLayout.left ||
      stageTop !== lastStageLayout.top ||
      stageW !== lastStageLayout.width ||
      stageH !== lastStageLayout.height ||
      rightOpenP !== lastStageLayout.rightOpenP
    );
    if (changed) {{
      stageEl.style.left = stageLeft + 'px';
      stageEl.style.top = stageTop + 'px';
      stageEl.style.width = stageW + 'px';
      stageEl.style.height = stageH + 'px';
      stageEl.style.setProperty('--hk-right-open-p', String(rightOpenP));
      stageEl.setAttribute('data-hk-right-open', rightOpen ? '1' : '0');
      lastStageLayout.left = stageLeft;
      lastStageLayout.top = stageTop;
      lastStageLayout.width = stageW;
      lastStageLayout.height = stageH;
      lastStageLayout.rightOpenP = rightOpenP;
    }}
    if (runStarfield) renderCrispStarfield(stageW, stageH);
    return changed;
  }}

  function startGeometryTrack(durationMs) {{
    if (!document.documentElement.classList.contains('hakimi-theme-on') || !stageEl) return;
    if (typeof requestAnimationFrame !== 'function') {{
      syncStageGeometry(true);
      scheduleScan();
      return;
    }}
    const token = ++geoTrackToken;
    const startedAt = performance.now();
    const duration = Math.min(600, Math.max(120, Number(durationMs) || 520));
    const deadline = startedAt + duration;
    let stableFrames = 0;
    let lastKey = '';
    const step = () => {{
      if (token !== geoTrackToken) return;
      syncStageGeometry(false);
      const key = lastStageLayout.left + ':' + lastStageLayout.top + ':' + lastStageLayout.width + ':' + lastStageLayout.height + ':' + lastStageLayout.rightOpenP;
      if (key === lastKey) stableFrames++;
      else {{
        stableFrames = 0;
        lastKey = key;
      }}
      const now = performance.now();
      if (now >= deadline || (stableFrames >= 8 && now - startedAt >= 200)) {{
        syncStageGeometry(true);
        scheduleScan();
        return;
      }}
      requestAnimationFrame(step);
    }};
    requestAnimationFrame(step);
  }}

  let layoutRO = null;
  let roTargets = new Set();
  function syncLayoutObserver(targets) {{
    if (typeof ResizeObserver !== 'function') return;
    if (!layoutRO) {{
      layoutRO = new ResizeObserver((entries) => {{
        let dirty = false;
        for (let i = 0; i < entries.length; i++) {{
          const ent = entries[i];
          const target = ent.target;
          if (!target || !target.isConnected) continue;
          const rect = target.getBoundingClientRect();
          const w = Math.round(rect.width);
          const l = Math.round(rect.left);
          const prevW = target.__hkLastW;
          const prevL = target.__hkLastL;
          target.__hkLastW = w;
          target.__hkLastL = l;
          if (prevW !== undefined && (Math.abs(w - prevW) >= 1 || Math.abs(l - prevL) >= 1)) {{
            dirty = true;
          }}
        }}
        if (dirty) {{
          discoverSlidingRightPaneFromChatCol(window.innerWidth || 1920, window.innerHeight || 1080);
          syncStageGeometry(false);
          startGeometryTrack(520);
          scheduleScan();
        }}
      }});
    }}
    const nextSet = new Set(targets.filter(Boolean));
    roTargets.forEach((el) => {{
      if (!nextSet.has(el)) {{
        try {{ layoutRO.unobserve(el); }} catch (_) {{}}
      }}
    }});
    nextSet.forEach((el) => {{
      if (!roTargets.has(el)) {{
        const rect = el.getBoundingClientRect();
        el.__hkLastW = Math.round(rect.width);
        el.__hkLastL = Math.round(rect.left);
        try {{ layoutRO.observe(el); }} catch (_) {{}}
      }}
    }});
    roTargets = nextSet;
  }}

  let bootSplashActive = false;
  let bootSplashEl = null;

  function scanAndLayout() {{
    if (bootSplashActive) return;
    if (!document.documentElement.classList.contains('hakimi-theme-on') || !stageEl) return;
    const vw = window.innerWidth || 1920;
    const vh = window.innerHeight || 1080;
    markAppRoot(vw, vh);

    let sidebarRight = 0;
    let topChromeBottom = 34;
    let rightPaneLeft = vw;
    let sidebarEl = null;
    let topChromeEl = null;
    const rightPaneEls = [];
    const separatorEls = [];

    const nodes = document.body ? document.body.querySelectorAll('div, main, section, aside, nav, header, footer, article, button, form') : [];
    const maxSidebarWidth = Math.min(vw * 0.48, Math.max(540, vw * 0.45));
    for (let i = 0; i < nodes.length; i++) {{
      const el = nodes[i];
      if (HK_OWN_IDS.has(el.id) || stageEl.contains(el)) continue;
      if (isFullscreenModal(el, vw, vh)) {{
        if (el.hasAttribute('data-hk-surface')) el.removeAttribute('data-hk-surface');
        continue;
      }}
      const rect = el.getBoundingClientRect();
      if (rect.width < 18 || rect.height < 8) continue;

      const curSurf = el.getAttribute('data-hk-surface');
      const st = getComputedStyle(el);

      if (
        rect.left <= 16 &&
        rect.width >= 160 &&
        rect.width <= maxSidebarWidth &&
        rect.height >= vh * 0.58 &&
        rect.right < vw - 140 &&
        !el.querySelector('[data-hk-surface="composer"], textarea:not(.xterm-helper-textarea)')
      ) {{
        const isSidebarLike = (curSurf === 'sidebar') || el.tagName === 'ASIDE' || el.tagName === 'NAV' || parseDarkOpaqueBg(st.backgroundColor);
        if (isSidebarLike) {{
          if (curSurf !== 'sidebar') el.setAttribute('data-hk-surface', 'sidebar');
          sidebarRight = Math.max(sidebarRight, Math.round(rect.right));
          sidebarEl = el;
          continue;
        }}
      }}

      const isFullTopBar = (rect.top <= 4 && rect.left <= 30 && rect.width >= vw * 0.72 && rect.height >= 24 && rect.height <= 80);
      const isChatTopToolbar = (
        rect.top >= 0 &&
        rect.top <= 64 &&
        rect.bottom <= 145 &&
        rect.height >= 28 &&
        rect.height <= 76 &&
        rect.width >= Math.max(320, (vw - sidebarRight) * 0.65) &&
        (el.tagName === 'HEADER' || curSurf === 'chrome' || parseDarkOpaqueBg(st.backgroundColor) || (el.className && typeof el.className === 'string' && /toolbar|topbar|header|titlebar|context-meter/i.test(el.className)))
      );
      if (isFullTopBar || isChatTopToolbar) {{
        if (curSurf === 'chrome' || el.tagName === 'HEADER' || parseDarkOpaqueBg(st.backgroundColor)) {{
          if (curSurf !== 'chrome') el.setAttribute('data-hk-surface', 'chrome');
          if (Math.round(rect.bottom) >= topChromeBottom) {{
            topChromeBottom = Math.round(rect.bottom);
            topChromeEl = el;
          }}
          continue;
        }}
      }}

      const minRightLeft = Math.max(vw * 0.25, sidebarRight + 220);
      if (
        curSurf !== 'stage' &&
        curSurf !== 'bubble' &&
        curSurf !== 'card' &&
        curSurf !== 'composer' &&
        curSurf !== 'sidebar' &&
        rect.left >= minRightLeft &&
        (sidebarRight === 0 || rect.left > sidebarRight + 40) &&
        rect.height >= vh * 0.45 &&
        rect.width >= 180 &&
        rect.width <= vw * 0.72 &&
        (el.querySelector('iframe, webview') || (rect.right >= vw - 24 && !el.querySelector('[data-hk-surface="composer"], textarea:not(.xterm-helper-textarea)') && (curSurf === 'pane' || el.tagName === 'ASIDE' || el.hasAttribute('data-panel') || el.hasAttribute('data-panel-id') || parseDarkOpaqueBg(st.backgroundColor))))
      ) {{
        if (el.querySelector('iframe, webview')) {{
          if (curSurf !== 'pane') el.setAttribute('data-hk-surface', 'pane');
        }}
        if (!rightPaneEls.some((p) => p === el || p.contains(el))) {{
          rightPaneEls.push(el);
        }}
        continue;
      }}

      if (isInsideOverlay(el)) {{
        if (parseDarkOpaqueBg(st.backgroundColor) && rect.width >= 100 && rect.height >= 28) {{
          if (curSurf !== 'card') el.setAttribute('data-hk-surface', 'card');
        }}
        continue;
      }}

      if (rect.width >= vw * 0.18 && rect.height <= 160 && isDarkGradientFade(st.backgroundImage)) {{
        if (curSurf !== 'fade') el.setAttribute('data-hk-surface', 'fade');
        continue;
      }}

      if (rect.top <= 72 && rect.height <= 46 && rect.width <= 180 && parseDarkOpaqueBg(st.backgroundColor)) {{
        if (curSurf !== 'chrome-btn') el.setAttribute('data-hk-surface', 'chrome-btn');
        continue;
      }}

      if (!parseDarkOpaqueBg(st.backgroundColor)) continue;

      if (rect.top <= 90 && rect.height >= 22 && rect.height <= 64 && rect.width >= 160) {{
        if (curSurf !== 'chrome') el.setAttribute('data-hk-surface', 'chrome');
        continue;
      }}

      if (rect.height >= 32 && rect.height <= 260 && rect.width >= 44 && rect.width <= 960 && parseFloat(st.borderRadius) >= 8) {{
        if (!el.querySelector('textarea, [contenteditable="true"], iframe, webview')) {{
          if (rect.width <= 460 && parseFloat(st.borderRadius) >= 14 && rect.height <= 120) {{
            if (curSurf !== 'bubble') el.setAttribute('data-hk-surface', 'bubble');
          }} else {{
            if (curSurf !== 'card') el.setAttribute('data-hk-surface', 'card');
          }}
          continue;
        }}
      }}

      if (rect.height >= vh * 0.45 && rect.width >= 260) {{
        if (curSurf !== 'stage') el.setAttribute('data-hk-surface', 'stage');
      }}
    }}

    const inputs = document.body ? document.body.querySelectorAll('textarea, [contenteditable="true"]') : [];
    for (let i = 0; i < inputs.length; i++) {{
      let cur = inputs[i].parentElement;
      for (let depth = 0; depth < 6 && cur && cur !== document.body; depth++, cur = cur.parentElement) {{
        const cr = cur.getBoundingClientRect();
        const cst = getComputedStyle(cur);
        const hasBorder = parseFloat(cst.borderTopWidth) > 0 || parseFloat(cst.borderRadius) >= 10;
        if (hasBorder && cr.height >= 48 && cr.height <= 360 && cr.width >= 220 && cr.width <= 960 && cr.bottom > vh * 0.55) {{
          if (cur.getAttribute('data-hk-surface') !== 'composer') cur.setAttribute('data-hk-surface', 'composer');
          break;
        }}
      }}
    }}

    if (sidebarEl) {{
      const sNodes = sidebarEl.querySelectorAll('div, button, a, li, section, header');
      for (let i = 0; i < sNodes.length; i++) {{
        const se = sNodes[i];
        const sr = se.getBoundingClientRect();
        if (sr.height < 18 || sr.height > 72 || sr.width < 40) continue;
        const sst = getComputedStyle(se);
        const rad = parseFloat(sst.borderRadius) || 0;
        const hasBorder = parseFloat(sst.borderTopWidth) > 0 && sst.borderTopColor !== 'rgba(0, 0, 0, 0)';
        const bgM = sst.backgroundColor && sst.backgroundColor.match(/rgba?\\((\\d+),\\s*(\\d+),\\s*(\\d+)(?:,\\s*([\\d.]+))?\\)/);
        const bgAlpha = bgM ? (bgM[4] === undefined ? 1 : +bgM[4]) : 0;
        const isNeutralBg = bgM && bgAlpha > 0.04 && Math.abs(+bgM[3] - +bgM[1]) < 16;
        const isActiveHint = se.getAttribute('aria-selected') === 'true' || se.getAttribute('aria-current') === 'page' || (rad >= 6 && hasBorder && isNeutralBg);
        if (isActiveHint) {{
          if (se.getAttribute('data-hk-surface') !== 'sidebar-active') se.setAttribute('data-hk-surface', 'sidebar-active');
        }} else if (parseDarkOpaqueBg(sst.backgroundColor)) {{
          if (se.getAttribute('data-hk-surface') !== 'sidebar-row') se.setAttribute('data-hk-surface', 'sidebar-row');
        }}
      }}
    }}

    const minSepLeft = Math.max(vw * 0.25, sidebarRight + 220);
    const sepNodes = document.body
      ? document.body.querySelectorAll('[data-panel-resize-handle-id], [role="separator"], [data-resize-handle], [class*="resize-handle" i], [class*="resizer" i]')
      : [];
    for (let i = 0; i < sepNodes.length; i++) {{
      const sep = sepNodes[i];
      if (HK_OWN_IDS.has(sep.id) || stageEl.contains(sep)) continue;
      const sr = sep.getBoundingClientRect();
      if (sr.left <= sidebarRight + 40) continue;
      if (sr.height >= vh * 0.40 && sr.width >= 1 && sr.width <= 20 && sr.left >= minSepLeft && sr.right < vw - 160) {{
        separatorEls.push(sep);
        rightPaneLeft = Math.min(rightPaneLeft, Math.round(sr.left));
      }}
    }}

    const rightPaneRoots = rightPaneEls
      .filter((el) => !rightPaneEls.some((other) => other !== el && other.contains(el)))
      .map((el) => makeRightPaneEntry(el));
    for (let i = 0; i < rightPaneRoots.length; i++) {{
      const left = getPaneVisibleLeft(rightPaneRoots[i].el, rightPaneRoots[i].clipChain, vw);
      if (left < rightPaneLeft) rightPaneLeft = left;
    }}

    layoutAnchors.sidebarEl = sidebarEl;
    layoutAnchors.topChromeEl = topChromeEl;
    layoutAnchors.mainChatColEl = resolveMainChatCol(sidebarRight, rightPaneLeft, vw, vh);
    layoutAnchors.rightPanes = rightPaneRoots;
    layoutAnchors.separators = separatorEls;

    const dyn = layoutAnchors.dynamicRightPanes;
    let dynWrite = 0;
    for (let i = 0; i < dyn.length; i++) {{
      const de = dyn[i];
      if (!de || !de.el || !de.el.isConnected) continue;
      if (sidebarRight > 0 && de.el.getBoundingClientRect().left <= sidebarRight + 40) continue;
      if (!isRightPaneCandidate(de.el, vw, vh)) continue;
      if (rightPaneRoots.some((r) => r.el === de.el)) continue;
      de.clipChain = collectClipAncestors(de.el);
      de.wrappers = collectLayoutParents(de.el, 2);
      dyn[dynWrite++] = de;
    }}
    dyn.length = dynWrite;

    const observedTargets = [sidebarEl, layoutAnchors.mainChatColEl, ...separatorEls];
    for (let i = 0; i < rightPaneRoots.length; i++) {{
      observedTargets.push(rightPaneRoots[i].el, ...rightPaneRoots[i].wrappers);
    }}
    for (let i = 0; i < dyn.length; i++) {{
      observedTargets.push(dyn[i].el, ...dyn[i].wrappers);
    }}
    syncLayoutObserver(observedTargets);
    syncStageGeometry(true);
  }}

  let scanTimer = null;
  function scheduleScan() {{
    if (bootSplashActive) return;
    if (scanTimer) return;
    scanTimer = setTimeout(() => {{
      scanTimer = null;
      if (!bootSplashActive) requestAnimationFrame(scanAndLayout);
    }}, 150);
  }}

  function setEnabled(on) {{
    document.documentElement.classList.toggle('hakimi-theme-on', on);
    try {{ localStorage.setItem(STORAGE_KEY, on ? '1' : '0'); }} catch (_) {{}}
    const btn = document.getElementById('hakimi-theme-toggle');
    if (btn) btn.textContent = on ? '✦ 星轨皮肤' : '✧ 原版';
    if (on) scheduleScan();
  }}

  function showBootSplash() {{
    try {{
      if (document.getElementById('hakimi-boot-splash')) return;
      try {{
        if (localStorage.getItem('hakimi_theme_skin_v1') === '0') return;
        if (sessionStorage.getItem('hakimi_boot_splash_played') === '1') return;
        sessionStorage.setItem('hakimi_boot_splash_played', '1');
      }} catch (_) {{}}

      const sp = document.createElement('div');
      sp.id = 'hakimi-boot-splash';
      bootSplashActive = true;
      bootSplashEl = sp;
      document.documentElement.classList.add('hakimi-splash-playing');
      sp.innerHTML =
        '<canvas class="hk-sp-cv"></canvas>' +
        '<div class="hk-sp-cn hk-sp-ca"></div><div class="hk-sp-cn hk-sp-cb"></div>' +
        '<div class="hk-sp-cn hk-sp-cc"></div><div class="hk-sp-cn hk-sp-cd"></div>' +
        '<div class="hk-sp-hud hk-sp-tl"></div>' +
        '<div class="hk-sp-hud hk-sp-tr"></div>' +
        '<div class="hk-sp-hud hk-sp-log"></div>' +
        '<div class="hk-sp-bar"><i></i><span>00%</span></div>' +
        '<div class="hk-sp-hud hk-sp-skip">CLICK / ESC TO SKIP</div>' +
        '<div class="hk-sp-orbit">' +
        '  <div class="hk-sp-ripple hk-sp-ripple-1"></div>' +
        '  <div class="hk-sp-ripple hk-sp-ripple-2"></div>' +
        '  <div class="hk-sp-shockwave"></div>' +
        '  <svg class="hk-sp-svg" viewBox="0 0 360 360">' +
        '    <defs>' +
        '      <path id="hk-sp-inner-path" d="M 180,180 m -66,0 a 66,66 0 1,1 132,0 a 66,66 0 1,1 -132,0"/>' +
        '      <path id="hk-sp-outer-path" d="M 180,180 m -146,0 a 146,146 0 1,1 292,0 a 146,146 0 1,1 -292,0"/>' +
        '      <path id="hk-sp-planet-orbit-mid" d="M -114,0 A 114,36 0 1,0 114,0 A 114,36 0 1,0 -114,0"/>' +
        '      <path id="hk-sp-planet-orbit-out" d="M -160,0 A 160,48 0 1,0 160,0 A 160,48 0 1,0 -160,0"/>' +
        '    </defs>' +
        '    <!-- 第一阶段：内核 3 层星轨阵 (由内而外 r=24~72) -->' +
        '    <g class="hk-tier hk-tier-1">' +
        '      <g class="hk-sp-core">' +
        '        <circle cx="180" cy="180" r="24" fill="rgba(255,212,107,0.20)"/>' +
        '        <polygon points="180,148 188,172 212,180 188,188 180,212 172,188 148,180 172,172" fill="#ffd46b" stroke="#fff9e8" stroke-width="1.2"/>' +
        '      </g>' +
        '      <g class="hk-sp-cw-fast">' +
        '        <circle cx="180" cy="180" r="46" fill="none" stroke="#ff9fd6" stroke-opacity="0.58" stroke-width="1" stroke-dasharray="5 4"/>' +
        '        <polygon points="180,128 191,169 232,180 191,191 180,232 169,191 128,180 169,169" fill="rgba(184,156,255,0.16)" stroke="#edd5a2" stroke-opacity="0.72" stroke-width="1"/>' +
        '      </g>' +
        '      <g class="hk-sp-ccw-mid">' +
        '        <circle cx="180" cy="180" r="74" fill="none" stroke="#edd5a2" stroke-opacity="0.60" stroke-width="1.05"/>' +
        '        <circle cx="180" cy="180" r="58" fill="none" stroke="#8f8be8" stroke-opacity="0.45" stroke-width="0.9" stroke-dasharray="2 5"/>' +
        '        <text class="hk-sp-ring-text-inner"><textPath href="#hk-sp-inner-path" startOffset="2%">✧ HAKIMI ✧ GEMINI CORE ✧ ASTRAL RESONANCE ✧</textPath></text>' +
        '      </g>' +
        '    </g>' +
        '    <!-- 第二阶段：向外延伸至 6 层星轨阵 (中环 r=86~122，外包干净 g 避免覆盖 SVG translate) -->' +
        '    <g class="hk-tier hk-tier-2">' +
        '      <g><g class="hk-sp-cw-mid">' +
        '        <polygon points="180,86 261,227 99,227" fill="none" stroke="#edd5a2" stroke-opacity="0.50" stroke-width="1"/>' +
        '        <polygon points="180,274 261,133 99,133" fill="none" stroke="#ff79d6" stroke-opacity="0.46" stroke-width="1"/>' +
        '      </g></g>' +
        '      <g><g transform="translate(180 180) rotate(-24)">' +
        '        <ellipse cx="0" cy="0" rx="114" ry="36" fill="none" stroke="#b89cff" stroke-opacity="0.52" stroke-width="1.1" stroke-dasharray="4 5"/>' +
        '        <circle r="4.2" fill="#ff9fd6"><animateMotion dur="3.4s" repeatCount="indefinite"><mpath href="#hk-sp-planet-orbit-mid"/></animateMotion></circle>' +
        '      </g></g>' +
        '      <g><g class="hk-sp-ccw-slow">' +
        '        <circle cx="180" cy="180" r="122" fill="none" stroke="#b89cff" stroke-opacity="0.52" stroke-width="1.1" stroke-dasharray="10 5 2 5"/>' +
        '        <polygon points="180,62 298,180 180,298 62,180" fill="none" stroke="#8f8be8" stroke-opacity="0.38" stroke-width="0.95"/>' +
        '        <polygon points="97,97 263,97 263,263 97,263" fill="none" stroke="#edd5a2" stroke-opacity="0.34" stroke-width="0.95"/>' +
        '      </g></g>' +
        '    </g>' +
        '    <!-- 第三阶段：继续向外延伸至 9 层终极星轨大阵 (外环 r=136~174) -->' +
        '    <g class="hk-tier hk-tier-3">' +
        '      <g><g class="hk-sp-cw-slow">' +
        '        <circle cx="180" cy="180" r="136" fill="none" stroke="#edd5a2" stroke-opacity="0.44" stroke-width="0.9" stroke-dasharray="2 6"/>' +
        '        <circle cx="180" cy="180" r="158" fill="none" stroke="#8f8be8" stroke-opacity="0.54" stroke-width="1.2"/>' +
        '        <text class="hk-sp-ring-text"><textPath href="#hk-sp-outer-path" startOffset="0%">✦ CELESTIAL ORBIT ✦ GEMINI NEURAL CONSTELLATION ✦ ANTIGRAVITY ✦ STARLIGHT ✦</textPath></text>' +
        '      </g></g>' +
        '      <g><g transform="translate(180 180) rotate(26)">' +
        '        <ellipse cx="0" cy="0" rx="160" ry="48" fill="none" stroke="#ffd46b" stroke-opacity="0.48" stroke-width="1.05" stroke-dasharray="3 6"/>' +
        '        <circle r="4.2" fill="#ffd46b"><animateMotion dur="4.2s" repeatCount="indefinite"><mpath href="#hk-sp-planet-orbit-out"/></animateMotion></circle>' +
        '      </g></g>' +
        '      <g><g class="hk-sp-ccw-slow">' +
        '        <circle cx="180" cy="180" r="174" fill="none" stroke="#ffd46b" stroke-opacity="0.56" stroke-width="1.15" stroke-dasharray="14 6 2 6"/>' +
        '        <polygon points="180,-2 183.2,6.5 191.5,9.5 183.2,12.5 180,21 176.8,12.5 168.5,9.5 176.8,6.5" fill="#ffd46b"/>' +
        '        <polygon points="180,339 183.2,347.5 191.5,350.5 183.2,353.5 180,362 176.8,353.5 168.5,350.5 176.8,347.5" fill="#ff79d6"/>' +
        '        <polygon points="350.5,168.5 353.5,176.8 362,180 353.5,183.2 350.5,191.5 347.5,183.2 339,180 347.5,176.8" fill="#edd5a2"/>' +
        '        <polygon points="9.5,168.5 12.5,176.8 21,180 12.5,183.2 9.5,191.5 6.5,183.2 -2,180 6.5,176.8" fill="#b89cff"/>' +
        '      </g></g>' +
        '    </g>' +
        '  </svg>' +
        '</div>' +
        '<div class="hk-sp-final">' +
        '  <div class="hk-sp-t1">GEMINI</div>' +
        '  <div class="hk-sp-t2">ANTIGRAVITY</div>' +
        '  <div class="hk-sp-t3">✦ 星轨合鸣 · GEMINI 核心已觉醒启动 ✦</div>' +
        '  <div class="hk-sp-t4"><i></i><span>群星落位 · HAKIMI COMPANION · ONLINE</span></div>' +
        '</div>';

      document.body.appendChild(sp);

      const cv = sp.querySelector('.hk-sp-cv');
      const ctx = cv.getContext('2d');
      const tlEl = sp.querySelector('.hk-sp-tl');
      const trEl = sp.querySelector('.hk-sp-tr');
      const logEl = sp.querySelector('.hk-sp-log');
      const barFill = sp.querySelector('.hk-sp-bar i');
      const barPct = sp.querySelector('.hk-sp-bar span');

      // 确定性伪随机
      let seed = 20261210;
      const rand = () => {{ seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }};

      // 从内置 ASSETS.hero（屏幕右下角同款哈基米立绘）高精采样：轮廓线稿 + 立体半调点云 + 全息柔光层
      let particles = [];
      let heroImgEl = null;
      let heroBox = {{ minX: 0, minY: 0, bw: 1, bh: 1, imgW: 1, imgH: 1 }};

      const buildFallbackParticles = () => {{
        const list = [];
        for (let i = 0; i < 1200; i++) {{
          const ang = rand() * Math.PI * 2;
          const r = 0.15 + Math.pow(rand(), 0.7) * 0.34;
          list.push({{
            tx: 0.5 + Math.cos(ang) * r,
            ty: 0.5 + Math.sin(ang) * r,
            edge: rand() > 0.55,
            spawnAng: rand() * Math.PI * 2,
            spawnR: 0.18 + rand() * 0.82,
            born: 2.1 + rand() * 1.6,
            gatherDur: 1.55 + rand() * 0.75,
            swirl: (rand() - 0.5) * 2.4,
            size: 1.0 + rand() * 1.4,
            ph: rand() * 6.28,
            rgb: [210, 185, 255],
          }});
        }}
        return list;
      }};

      const sampleHeroImage = () => {{
        try {{
          if (typeof ASSETS === 'undefined' || !ASSETS || !ASSETS.hero || !ASSETS.hero.b64) {{
            particles = buildFallbackParticles();
            return;
          }}
          const img = new Image();
          img.onload = () => {{
            try {{
              heroImgEl = img;
              const sw = 360;
              const sh = Math.max(180, Math.round(sw * (img.height / Math.max(1, img.width))));
              const off = document.createElement('canvas');
              off.width = sw;
              off.height = sh;
              const octx = off.getContext('2d');
              octx.drawImage(img, 0, 0, sw, sh);
              const data = octx.getImageData(0, 0, sw, sh).data;

              const edgePts = [];
              const fillPts = [];
              const alphaAt = (x, y) => {{
                if (x < 0 || y < 0 || x >= sw || y >= sh) return 0;
                return data[(y * sw + x) * 4 + 3];
              }};
              const lumAt = (x, y) => {{
                if (x < 0 || y < 0 || x >= sw || y >= sh) return 0;
                const idx = (y * sw + x) * 4;
                if (data[idx + 3] < 40) return 0;
                return data[idx] * 0.299 + data[idx + 1] * 0.587 + data[idx + 2] * 0.114;
              }};

              let minX = sw, maxX = 0, minY = sh, maxY = 0;
              for (let y = 1; y < sh - 1; y += 2) {{
                for (let x = 1; x < sw - 1; x += 2) {{
                  const a = alphaAt(x, y);
                  if (a < 55) continue;
                  if (x < minX) minX = x;
                  if (x > maxX) maxX = x;
                  if (y < minY) minY = y;
                  if (y > maxY) maxY = y;

                  const idx = (y * sw + x) * 4;
                  const r0 = data[idx], g0 = data[idx + 1], b0 = data[idx + 2];
                  const lum = (r0 * 0.299 + g0 * 0.587 + b0 * 0.114) / 255;

                  // 外轮廓检测 + 精细边缘梯度（猫耳、发丝、星饰、礼服褶皱）
                  const isOuter = (alphaAt(x - 2, y) < 40 || alphaAt(x + 2, y) < 40 || alphaAt(x, y - 2) < 40 || alphaAt(x, y + 2) < 40);
                  const gx = Math.abs(lumAt(x + 1, y) - lumAt(x - 1, y));
                  const gy = Math.abs(lumAt(x, y + 1) - lumAt(x, y - 1));
                  const grad = gx + gy;

                  // 柔和弱化五官正中心区域（不画生硬眼睛嘴巴），同时保留刘海与脸颊轮廓线
                  const ny = y / sh;
                  const nx = x / sw;
                  const inFaceCore = (ny > 0.23 && ny < 0.36 && nx > 0.40 && nx < 0.60);

                  // 将原图色彩与星轨紫金粉霓虹光泽融合，让形象既具体又统一美学
                  const nr = Math.min(255, Math.round(r0 * 0.58 + 225 * 0.42));
                  const ng = Math.min(255, Math.round(g0 * 0.52 + 190 * 0.48));
                  const nb = Math.min(255, Math.round(b0 * 0.58 + 255 * 0.42));

                  if (isOuter || (!inFaceCore && grad > 26)) {{
                    edgePts.push([x, y, isOuter ? 1.0 : 0.84, [nr, ng, nb]]);
                  }} else if (!inFaceCore && rand() < (0.24 + lum * 0.24)) {{
                    fillPts.push([x, y, 0.46 + lum * 0.26, [nr, ng, nb]]);
                  }} else if (inFaceCore && rand() < 0.08) {{
                    fillPts.push([x, y, 0.30, [245, 224, 240]]);
                  }}
                }}
              }}

              const bw = Math.max(1, maxX - minX);
              const bh = Math.max(1, maxY - minY);
              heroBox = {{ minX: minX / sw, minY: minY / sh, bw: bw / sw, bh: bh / sh, imgW: img.width, imgH: img.height }};

              const out = [];
              const maxEdge = 1750;
              const maxFill = 850;
              const eStep = Math.max(1, edgePts.length / maxEdge);
              for (let i = 0; i < edgePts.length; i += eStep) {{
                const pt = edgePts[Math.floor(i)];
                out.push({{
                  tx: (pt[0] - minX) / bw,
                  ty: (pt[1] - minY) / bh,
                  edge: true,
                  weight: pt[2],
                  rgb: pt[3],
                  spawnAng: rand() * Math.PI * 2,
                  spawnR: 0.20 + rand() * 0.80,
                  born: 4.80 + rand() * 2.55,
                  gatherDur: 2.05 + rand() * 0.95,
                  swirl: (rand() > 0.5 ? 1 : -1) * (1.2 + rand() * 1.7),
                  size: pt[2] > 0.92 ? (1.35 + rand() * 0.75) : (1.05 + rand() * 0.65),
                  ph: rand() * 6.28,
                }});
              }}
              const fStep = Math.max(1, fillPts.length / maxFill);
              for (let i = 0; i < fillPts.length; i += fStep) {{
                const pt = fillPts[Math.floor(i)];
                out.push({{
                  tx: (pt[0] - minX) / bw,
                  ty: (pt[1] - minY) / bh,
                  edge: false,
                  weight: pt[2],
                  rgb: pt[3],
                  spawnAng: rand() * Math.PI * 2,
                  spawnR: 0.12 + rand() * 0.88,
                  born: 5.05 + rand() * 2.75,
                  gatherDur: 2.15 + rand() * 1.00,
                  swirl: (rand() > 0.5 ? 1 : -1) * (1.4 + rand() * 1.9),
                  size: 0.85 + rand() * 0.75,
                  ph: rand() * 6.28,
                }});
              }}
              particles = out.length > 100 ? out : buildFallbackParticles();
            }} catch (_) {{
              particles = buildFallbackParticles();
            }}
          }};
          img.onerror = () => {{ particles = buildFallbackParticles(); }};
          img.src = 'data:image/webp;base64,' + ASSETS.hero.b64;
        }} catch (_) {{
          particles = buildFallbackParticles();
        }}
      }};
      sampleHeroImage();

      const logs = [
        [0.35, 'IGNITING INNER 3-TIER MAGIC CORE', 'OK'],
        [1.90, 'EXTENDING OUTWARD TO 6-TIER ARRAY', 'OK'],
        [3.55, 'EXPANDING FULL 9-TIER ASTRAL CIRCLE', 'MAX'],
        [4.95, 'EMITTING 5200 STARDUST MOTES', 'OK'],
        [6.85, 'ASTRAL VORTEX TURBULENCE SURGE', 'STORM'],
        [9.05, 'CALMING STORM -> MATERIALIZING HAKIMI', 'ONLINE'],
      ];

      let closed = false;
      let rafId = 0;
      const t0 = performance.now();
      const T6_MS = 1800;
      const T9_MS = 3500;
      const VANISH_MS = 6700;
      const READY_MS = 10900;
      const TOTAL_MS = 14500;

      const resize = () => {{
        const dpr = Math.min(window.devicePixelRatio || 1, 1.25);
        cv.width = Math.max(1, Math.floor(window.innerWidth * dpr));
        cv.height = Math.max(1, Math.floor(window.innerHeight * dpr));
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      }};
      resize();

      const onKey = (e) => {{ if (e.key === 'Escape') dismiss(); }};
      window.addEventListener('keydown', onKey);
      window.addEventListener('resize', resize, {{ passive: true }});

      const dismiss = () => {{
        if (closed) return;
        closed = true;
        if (rafId) cancelAnimationFrame(rafId);
        window.removeEventListener('keydown', onKey);
        window.removeEventListener('resize', resize);
        bootSplashActive = false;
        document.documentElement.classList.remove('hakimi-splash-playing');
        try {{
          if (typeof syncStageGeometry === 'function') syncStageGeometry(true);
          if (typeof scheduleScan === 'function') scheduleScan();
        }} catch (_) {{}}
        sp.classList.add('hk-splash-hide');
        setTimeout(() => {{
          try {{ sp.remove(); }} catch (_) {{}}
          if (bootSplashEl === sp) bootSplashEl = null;
        }}, 640);
      }};
      sp.addEventListener('click', dismiss, {{ once: true }});

      requestAnimationFrame(() => {{ if (!closed) sp.classList.add('hk-splash-active'); }});

      const easeInOut = (x) => {{
        const c = x < 0 ? 0 : x > 1 ? 1 : x;
        return c < 0.5 ? 4 * c * c * c : 1 - Math.pow(-2 * c + 2, 3) / 2;
      }};

      const PALETTE = [
        'rgb(188,162,255)',
        'rgb(238,214,162)',
        'rgb(255,152,218)',
        'rgb(218,200,255)',
        'rgb(255,228,176)',
        'rgb(255,248,228)',
      ];
      let lastHudMs = -999;
      let lastLogHtml = '';

      const tick = (now) => {{
        if (closed) return;
        const ms = now - t0;
        const sec = ms / 1000;
        const w = window.innerWidth || 1280;
        const h = window.innerHeight || 720;
        ctx.clearRect(0, 0, w, h);

        const cx = w * 0.5;
        const cy = h * 0.5;
        const magicR = Math.min(w, h) * 0.28;

        const figH = Math.min(h * 0.80, 700);
        const aspect = (heroBox.bw * heroBox.imgW) / Math.max(1, heroBox.bh * heroBox.imgH);
        const figW = figH * (isFinite(aspect) && aspect > 0.3 && aspect < 1.8 ? aspect : 0.72);
        const figLeft = (w > 780 ? w * 0.68 : w * 0.5) - figW * 0.5;
        const figTop = (w > 780 ? h * 0.50 : h * 0.36) - figH * 0.5;

        const matP = easeInOut((sec - 10.65) / 1.35);
        const particleFadeOut = 1 - easeInOut((sec - 10.90) / 1.35);

        if (heroImgEl && matP > 0.005) {{
          const bobY = Math.sin(sec * 1.9) * 5 * matP;
          ctx.save();
          const glowR = Math.max(figW, figH) * 0.58;
          const rg = ctx.createRadialGradient(figLeft + figW * 0.5, figTop + figH * 0.48 + bobY, 10, figLeft + figW * 0.5, figTop + figH * 0.48 + bobY, glowR);
          rg.addColorStop(0, `rgba(184,156,255,${{(0.28 * matP).toFixed(3)}})`);
          rg.addColorStop(0.55, `rgba(237,213,162,${{(0.10 * matP).toFixed(3)}})`);
          rg.addColorStop(1, 'rgba(16,15,37,0)');
          ctx.fillStyle = rg;
          ctx.fillRect(figLeft - glowR * 0.4, figTop - glowR * 0.2, figW + glowR * 0.8, figH + glowR * 0.4);

          ctx.globalAlpha = matP;
          ctx.drawImage(
            heroImgEl,
            heroBox.minX * heroBox.imgW,
            heroBox.minY * heroBox.imgH,
            heroBox.bw * heroBox.imgW,
            heroBox.bh * heroBox.imgH,
            figLeft,
            figTop + bobY,
            figW,
            figH
          );
          ctx.restore();
        }}

        // 4.75s 起：9层魔法阵孕育星尘 -> 6.65s 超新星引爆 -> 全屏星海漂浮 -> 汇聚实体化（极速无 GC 批处理渲染）
        if (sec >= 4.75 && particles.length > 0 && particleFadeOut > 0.005) {{
          const scanP = (sec - 10.40) / 1.25;
          const scanY = figTop + scanP * figH;

          const blastT = (sec - 6.65) / 1.15;
          if (blastT > 0 && blastT < 1) {{
            const bEase = 1 - Math.pow(1 - blastT, 3);
            const bR = bEase * Math.hypot(w, h) * 0.62;
            const bAl = (1 - blastT) * (1 - blastT);
            ctx.save();
            ctx.strokeStyle = PALETTE[4];
            ctx.globalAlpha = bAl * 0.85;
            ctx.lineWidth = 3.5 * (1 - blastT) + 0.8;
            ctx.beginPath();
            ctx.arc(cx, cy, bR, 0, Math.PI * 2);
            ctx.stroke();

            const flashAl = Math.max(0, 1 - blastT * 2.8) * 0.42;
            if (flashAl > 0.005) {{
              ctx.globalAlpha = flashAl;
              const fg = ctx.createRadialGradient(cx, cy, 4, cx, cy, Math.min(w, h) * 0.45);
              fg.addColorStop(0, '#fff4d6');
              fg.addColorStop(0.45, '#b89cff');
              fg.addColorStop(1, 'rgba(16,15,37,0)');
              ctx.fillStyle = fg;
              ctx.fillRect(0, 0, w, h);
            }}
            ctx.restore();
          }}

          const postBlast = Math.max(0, sec - 6.65);
          const burstSpread = postBlast > 0 ? (1 - Math.exp(-postBlast * 2.8)) : 0;
          const burstStreak = postBlast > 0 ? Math.exp(-postBlast * 2.9) : 0;
          const diag = Math.max(1, Math.hypot(w, h));
          const scaleX = (w / diag) * 1.18;
          const scaleY = (h / diag) * 1.18;

          ctx.save();
          ctx.globalAlpha = Math.min(1, particleFadeOut * 0.9);
          const doRays = burstStreak > 0.14;
          if (doRays) ctx.lineWidth = 1.25;

          // 按预计算色桶分组减少状态切换与字符串 GC
          const buckets = [[], [], [], [], [], []];
          for (let i = 0; i < particles.length; i++) {{
            const p = particles[i];
            if (sec < p.born) continue;
            const age = sec - p.born;
            const rotAng = p.spawnAng + (age < 2.0 ? age : 2.0) * 0.85;
            const sx = cx + Math.cos(rotAng) * magicR * p.spawnR * 0.85;
            const sy = cy + Math.sin(rotAng) * magicR * p.spawnR * 0.85;

            const outDist = (0.12 + Math.pow(p.spawnR, 0.72) * 0.58) * diag;
            const driftX = Math.sin(sec * 1.15 + p.ph) * 44 + Math.cos(sec * 0.72 + p.ty * 4.2) * 30;
            const driftY = Math.cos(sec * 1.05 + p.ph * 1.3) * 36 + Math.sin(sec * 0.85 + p.tx * 4.2) * 26;
            const bx = cx + Math.cos(p.spawnAng) * outDist * scaleX + driftX * burstSpread;
            const by = cy + Math.sin(p.spawnAng) * outDist * scaleY + driftY * burstSpread;

            const expX = sx + (bx - sx) * burstSpread;
            const expY = sy + (by - sy) * burstSpread;

            const tx = figLeft + p.tx * figW;
            const ty = figTop + p.ty * figH;

            const gatherT = easeInOut((sec - 8.55 - p.spawnR * 0.35) / 2.05);
            const inv = 1 - gatherT;
            const curveAmt = Math.sin(gatherT * Math.PI) * 38 * (p.swirl > 0 ? 1 : -1);
            const mx = (expX + tx) * 0.5 + Math.cos(p.spawnAng + 1.57) * curveAmt;
            const my = (expY + ty) * 0.5 + Math.sin(p.spawnAng + 1.57) * curveAmt;

            let px = inv * inv * expX + 2 * inv * gatherT * mx + gatherT * gatherT * tx;
            let py = inv * inv * expY + 2 * inv * gatherT * my + gatherT * gatherT * ty;

            if (gatherT > 0.94) {{
              const floatAmp = p.edge ? 0.35 : 0.7;
              px += Math.sin(sec * 2.0 + p.ph) * floatAmp;
              py += Math.cos(sec * 1.7 + p.ph) * floatAmp;
            }}

            const isScan = (scanP > 0 && scanP < 1.15 && gatherT > 0.8 && Math.abs(py - scanY) < 42);
            const bIdx = isScan ? 5 : (i % 5);
            const d = (p.size * (0.85 + 0.2 * gatherT) + (isScan ? 0.9 : 0)) * 1.85;
            buckets[bIdx].push(px, py, d, p.spawnAng, p.spawnR, gatherT);
          }}

          for (let b = 0; b < 6; b++) {{
            const arr = buckets[b];
            if (!arr.length) continue;
            ctx.fillStyle = PALETTE[b];
            if (doRays) {{
              ctx.strokeStyle = PALETTE[b];
              ctx.beginPath();
              for (let j = 0; j < arr.length; j += 6) {{
                const px = arr[j], py = arr[j + 1], d = arr[j + 2], ang = arr[j + 3], sr = arr[j + 4], gt = arr[j + 5];
                if (gt < 0.15 && (j % 18 === 0)) {{
                  const rayLen = (14 + sr * 32) * burstStreak;
                  ctx.moveTo(px - Math.cos(ang) * rayLen, py - Math.sin(ang) * rayLen);
                  ctx.lineTo(px, py);
                }} else {{
                  ctx.fillRect(px - d * 0.5, py - d * 0.5, d, d);
                }}
              }}
              ctx.stroke();
            }} else {{
              for (let j = 0; j < arr.length; j += 6) {{
                const px = arr[j], py = arr[j + 1], d = arr[j + 2];
                ctx.fillRect(px - d * 0.5, py - d * 0.5, d, d);
              }}
            }}
          }}
          ctx.restore();

          if (scanP > 0 && scanP < 1) {{
            const g = ctx.createLinearGradient(figLeft, scanY - 24, figLeft, scanY + 24);
            g.addColorStop(0, 'rgba(255,212,107,0)');
            g.addColorStop(0.5, `rgba(255,232,174,${{(0.42 * particleFadeOut).toFixed(2)}})`);
            g.addColorStop(1, 'rgba(255,212,107,0)');
            ctx.fillStyle = g;
            ctx.fillRect(figLeft - 32, scanY - 24, figW + 64, 48);
          }}
        }}

        // 节流更新 DOM HUD（每 120ms 一次，彻底避免与 Electron 启动抢主线程）
        if (ms - lastHudMs >= 120) {{
          lastHudMs = ms;
          const prog = Math.min(1, ms / READY_MS);
          const pct = Math.floor(prog * 100);
          barFill.style.width = pct + '%';
          barPct.textContent = (pct < 10 ? '0' : '') + pct + '%';

          const tierTxt = ms >= T9_MS ? '9-TIER (MAX)' : (ms >= T6_MS ? '6-TIER' : '3-TIER');
          const stateTxt = ms >= READY_MS
            ? '<span class="hk-sp-ok">AWAKENED</span>'
            : (ms >= 8550 ? 'CONVERGING' : (ms >= VANISH_MS ? 'SUPERNOVA_DRIFT' : (ms >= 4800 ? 'CHARGING' : 'ARRAY_' + tierTxt)));
          tlEl.innerHTML =
            '<span class="hk-sp-k">SYS  //</span> ANTIGRAVITY-OS\\n' +
            '<span class="hk-sp-k">CORE //</span> GEMINI NEURAL\\n' +
            '<span class="hk-sp-k">MODE //</span> ' + stateTxt;
          trEl.innerHTML =
            '<span class="hk-sp-k">ARRAY //</span> ' + tierTxt + '\\n' +
            '<span class="hk-sp-k">MOTES //</span> ' + (sec < 4.75 ? 0 : Math.min(particles.length, Math.floor((sec - 4.75) * 1400))) + '\\n' +
            '<span class="hk-sp-k">SYNC  //</span> ' + (prog * 99.9).toFixed(1) + '%';

          let logHtml = '';
          for (let i = 0; i < logs.length; i++) {{
            const [tStart, msg, tag] = logs[i];
            if (sec >= tStart) {{
              const done = sec >= tStart + 0.80;
              const shown = done ? msg : msg.slice(0, Math.max(1, Math.floor((sec - tStart) / 0.80 * msg.length)));
              logHtml += '> ' + shown + (done ? ' ... <span class="hk-sp-ok">[' + tag + ']</span>' : '<span class="hk-sp-cur"></span>') + '\\n';
            }}
          }}
          if (logHtml !== lastLogHtml) {{
            lastLogHtml = logHtml;
            logEl.innerHTML = logHtml;
          }}
        }}

        if (ms >= T6_MS && !sp.classList.contains('hk-splash-t6')) {{
          sp.classList.add('hk-splash-t6');
        }}
        if (ms >= T9_MS && !sp.classList.contains('hk-splash-t9')) {{
          sp.classList.add('hk-splash-t9');
        }}
        if (ms >= VANISH_MS && !sp.classList.contains('hk-splash-vanish')) {{
          sp.classList.add('hk-splash-vanish');
        }}
        if (ms >= READY_MS && !sp.classList.contains('hk-splash-ready')) {{
          sp.classList.add('hk-splash-ready');
        }}
        if (ms >= TOTAL_MS) {{
          dismiss();
          return;
        }}
        rafId = requestAnimationFrame(tick);
      }};
      rafId = requestAnimationFrame(tick);
    }} catch (_) {{
      bootSplashActive = false;
      document.documentElement.classList.remove('hakimi-splash-playing');
      const stale = document.getElementById('hakimi-boot-splash');
      if (stale) try {{ stale.remove(); }} catch (__) {{}}
      bootSplashEl = null;
    }}
  }}

  function mount() {{
    if (document.getElementById('hakimi-theme-style')) return;
    const style = document.createElement('style');
    style.id = 'hakimi-theme-style';
    style.textContent = CSS_TEXT;
    document.head.append(style);
    showBootSplash();

    stageEl = document.createElement('div');
    stageEl.id = 'hakimi-theme-stage';
    stageEl.innerHTML =
      '<canvas class="hk-bg-canvas" data-asset="backdrop"></canvas>' +
      '<canvas class="hk-stars-canvas"></canvas>' +
      BG_SVG +
      '<div class="hk-meteor"></div>' +
      '<div class="hk-props-layer">' +
      '  <canvas class="hk-prop hk-ribbon" data-asset="ribbon"></canvas>' +
      '  <div class="hk-pendant-wrap"><div class="hk-pendant-cord"></div><canvas class="hk-pendant" data-asset="pendant"></canvas></div>' +
      '  <div class="hk-hourglass-unit">' +
      '    <div class="hk-hg-thread"></div>' +
           HG_ANCHOR_SVG +
      '    <div class="hk-hg-glow"></div>' +
           HG_RING_SVG +
      '    <canvas class="hk-hourglass" data-asset="hourglass"></canvas>' +
      '  </div>' +
      '  <div class="hk-bl-group">' +
      '    <canvas class="hk-cat" data-asset="cat"></canvas>' +
      '    <div class="hk-lantern-wrap"><div class="hk-lantern-glow"></div><canvas class="hk-lantern" data-asset="lantern"></canvas></div>' +
      '  </div>' +
      '  <div class="hk-hero-unit">' +
           HERO_BACK_SVG +
      '    <canvas class="hk-hero" data-asset="hero"></canvas>' +
           HERO_FRONT_SVG +
      '  </div>' +
      '</div>' +
      BOKEH_HTML +
      '<div class="hk-reading-veil"></div>' +
      FRAME_SVG;
    document.body.prepend(stageEl);
    starsCanvasEl = stageEl.querySelector('.hk-stars-canvas');

    stageEl.querySelectorAll('canvas[data-asset]').forEach((cv) => {{
      const key = cv.getAttribute('data-asset');
      paintCutoutCanvas(cv, ASSETS[key]);
    }});

    const btn = document.createElement('button');
    btn.id = 'hakimi-theme-toggle';
    btn.type = 'button';
    btn.title = '切换哈基米星轨动态皮肤 / 原版背景';
    btn.addEventListener('click', () => setEnabled(!document.documentElement.classList.contains('hakimi-theme-on')));
    document.body.append(btn);

    let saved = '1';
    try {{ saved = localStorage.getItem(STORAGE_KEY) ?? '1'; }} catch (_) {{}}
    setEnabled(saved !== '0');
    setupFileContextMenu();

    const isOwnNode = (n) => Boolean(n && n.nodeType === 1 && (HK_OWN_IDS.has(n.id) || (stageEl && stageEl.contains(n)) || (bootSplashEl && bootSplashEl.contains(n))));
    const layoutMutationAttrs = new Set(['style', 'class', 'hidden', 'aria-expanded']);

    document.addEventListener('keydown', (ev) => {{
      if (bootSplashActive) return;
      if (!ev || ev.repeat || isOwnNode(ev.target)) return;
      if (ev.ctrlKey || ev.metaKey || ev.altKey) {{
        startGeometryTrack(520);
        scheduleScan();
      }}
    }}, true);

    document.addEventListener('click', (ev) => {{
      if (bootSplashActive) return;
      if (ev.target && isOwnNode(ev.target)) return;
      startGeometryTrack(520);
      scheduleScan();
    }}, {{ passive: true, capture: true }});

    const handleLayoutTransition = (ev) => {{
      if (bootSplashActive) return;
      const target = ev.target;
      if (!target || target.nodeType !== 1 || isOwnNode(target)) return;
      const now = performance.now();
      if ((ev.type === 'transitionrun' || ev.type === 'animationstart') && now - lastGeoEventTs < 40) return;
      lastGeoEventTs = now;
      const vh = window.innerHeight || 1080;
      if (!isLayoutSizedTransitionTarget(target, vh)) return;
      registerGeometryCandidate(target);
      syncStageGeometry(false);
      startGeometryTrack(520);
    }};
    document.addEventListener('transitionrun', handleLayoutTransition, true);
    document.addEventListener('animationstart', handleLayoutTransition, true);
    document.addEventListener('transitionend', handleLayoutTransition, true);
    document.addEventListener('animationend', handleLayoutTransition, true);

    const mo = new MutationObserver((records) => {{
      if (bootSplashActive) return;
      let needScan = false;
      let layoutDirty = false;
      const vw = window.innerWidth || 1920;
      const vh = window.innerHeight || 1080;
      for (let i = 0; i < records.length; i++) {{
        const rec = records[i];
        if (isOwnNode(rec.target)) continue;
        if (rec.type === 'childList') {{
          let hasExternal = false;
          for (let j = 0; j < rec.addedNodes.length; j++) {{
            const added = rec.addedNodes[j];
            if (isOwnNode(added)) continue;
            hasExternal = true;
            if (added.nodeType === 1) {{
              if (isPanelLikeElement(added) || isRightPaneCandidate(added, vw, vh)) {{
                registerGeometryCandidate(added);
                layoutDirty = true;
              }} else if (added.parentElement && isRightPaneCandidate(added.parentElement, vw, vh)) {{
                registerGeometryCandidate(added.parentElement);
                layoutDirty = true;
              }}
            }}
          }}
          if (!hasExternal) {{
            for (let j = 0; j < rec.removedNodes.length; j++) {{
              const removed = rec.removedNodes[j];
              if (isOwnNode(removed)) continue;
              hasExternal = true;
              if (removed.nodeType === 1 && isPanelLikeElement(removed)) layoutDirty = true;
            }}
          }}
          if (hasExternal) needScan = true;
        }} else {{
          const attr = rec.attributeName;
          if (layoutMutationAttrs.has(attr) && !isLargeLayoutMutationTarget(rec.target, vh)) continue;
          needScan = true;
          if (isLargeLayoutMutationTarget(rec.target, vh) || isPanelLikeElement(rec.target)) {{
            registerGeometryCandidate(rec.target);
            layoutDirty = true;
          }}
        }}
      }}
      if (needScan) {{
        if (layoutDirty) {{
          syncStageGeometry(false);
          startGeometryTrack(520);
        }}
        scheduleScan();
      }}
    }});
    mo.observe(document.body, {{
      childList: true,
      subtree: true,
      attributes: true,
      attributeFilter: ['aria-selected', 'aria-current', 'aria-expanded', 'data-active', 'data-state', 'hidden', 'style', 'class'],
    }});
    window.addEventListener('resize', () => {{
      syncStageGeometry(false);
      startGeometryTrack(260);
      scheduleScan();
    }}, {{ passive: true }});
  }}

{file_ctx_js}

  if (document.body && document.head) mount();
  else document.addEventListener('DOMContentLoaded', mount, {{ once: true }});
}})();"""
    return js.encode("utf-8")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _resolve_asar_candidate(raw: str | Path | None) -> Path | None:
    if not raw:
        return None
    p = Path(str(raw).strip().strip('"').strip("'"))
    if p.is_file() and p.name.lower() == "app.asar":
        return p
    if p.is_file() and p.suffix.lower() == ".exe":
        cand = p.parent / "resources" / "app.asar"
        if cand.is_file():
            return cand
    if p.is_dir():
        for sub in (p / "resources" / "app.asar", p / "app.asar"):
            if sub.is_file():
                return sub
    return None


def _find_asar_via_registry() -> list[Path]:
    found = []
    if os.name != "nt":
        return found
    try:
        import winreg
        roots = [
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
        ]
        for hive, subkey in roots:
            try:
                with winreg.OpenKey(hive, subkey) as key:
                    count = winreg.QueryInfoKey(key)[0]
                    for i in range(count):
                        try:
                            name = winreg.EnumKey(key, i)
                            with winreg.OpenKey(key, name) as sk:
                                try:
                                    disp, _ = winreg.QueryValueEx(sk, "DisplayName")
                                except OSError:
                                    disp = name
                                if "antigravity" not in str(disp).lower():
                                    continue
                                for val_name in ("InstallLocation", "DisplayIcon"):
                                    try:
                                        val, _ = winreg.QueryValueEx(sk, val_name)
                                        val_clean = str(val).split(",")[0].strip().strip('"')
                                        c = _resolve_asar_candidate(val_clean)
                                        if c and c not in found:
                                            found.append(c)
                                    except OSError:
                                        pass
                        except OSError:
                            continue
            except OSError:
                continue
    except Exception:
        pass
    return found


def find_asar(explicit: str | None = None) -> Path:
    if explicit:
        c = _resolve_asar_candidate(explicit)
        if c:
            return c
        raise FileNotFoundError(f"指定的路径下未找到 app.asar：{explicit}")

    env_path = os.environ.get("ANTIGRAVITY_ASAR")
    if env_path:
        c = _resolve_asar_candidate(env_path)
        if c:
            return c

    candidates = [
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs/antigravity/resources/app.asar",
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs/Antigravity/resources/app.asar",
        Path(os.environ.get("ProgramFiles", "")) / "Antigravity/resources/app.asar",
        Path(os.environ.get("ProgramFiles(x86)", "")) / "Antigravity/resources/app.asar",
        Path("/Applications/Antigravity.app/Contents/Resources/app.asar"),
    ]
    for p in candidates:
        if p and p.is_file():
            return p

    for p in _find_asar_via_registry():
        if p.is_file():
            return p

    raise FileNotFoundError(
        "未自动找到 Antigravity 的 resources/app.asar。\n"
        "请把 Antigravity.exe 或 resources\\app.asar 直接拖到 install.bat 上运行，\n"
        "或通过命令行传入路径：python hakimi_theme_patch.py install <Antigravity安装目录或app.asar路径>"
    )


def walk_entries(files: dict):
    for entry in files.values():
        if "files" in entry:
            yield from walk_entries(entry["files"])
        elif "offset" in entry:
            yield entry


def unpack_asar(archive: bytes):
    marker, header_size, padded, length = struct.unpack_from("<4I", archive)
    if marker != 4 or padded + 4 != header_size or not (16 + length <= 8 + header_size <= len(archive)):
        raise ValueError("无法识别 ASAR 文件头")
    tree = json.loads(archive[16 : 16 + length])
    return tree, archive[8 + header_size :]


def patch_preload(old: bytes, installing: bool, inject_js: bytes = b"") -> bytes:
    if BEGIN in old or END in old:
        if old.count(BEGIN) != 1 or old.count(END) != 1:
            raise ValueError("检测到不完整的旧皮肤补丁标记")
        left, _, tail = old.partition(BEGIN)
        _, match, right = tail.partition(END)
        if not match:
            raise ValueError("检测到不匹配的旧皮肤补丁标记")
        clean = left + right
    else:
        clean = old
    return (clean + BEGIN + inject_js + END) if installing else clean


def transform_asar(archive: bytes, action: str, inject_js: bytes = b"") -> bytes:
    tree, payload = unpack_asar(archive)
    files = tree["files"]

    def read_entry(entry):
        off = int(entry["offset"])
        return payload[off : off + entry["size"]]

    pkg = json.loads(read_entry(files["package.json"]))
    if pkg.get("name") != "antigravity":
        raise ValueError(f"目标 app.asar 不是 Antigravity（name={pkg.get('name')}）")

    pre = files["dist"]["files"]["preload.js"]
    orig_pre = read_entry(pre)
    has_sticker = STICKER_MARKER in orig_pre
    has_theme = (BEGIN in orig_pre and END in orig_pre)

    if action == "status":
        print(f"皮肤补丁状态: {'已安装' if has_theme else '未安装'}")
        print(f"表情包缩小补丁: {'已保留' if has_sticker else '未安装'}")
        return archive

    new_pre = patch_preload(orig_pre, installing=(action == "install"), inject_js=inject_js)
    if has_sticker and STICKER_MARKER not in new_pre:
        raise ValueError("安全检查失败：表情包补丁标记意外丢失，已中止！")
    if new_pre == orig_pre:
        return archive

    start = int(pre["offset"])
    stop = start + pre["size"]
    delta = len(new_pre) - (stop - start)
    new_payload = payload[:start] + new_pre + payload[stop:]

    for entry in walk_entries(files):
        e_start = int(entry["offset"])
        e_stop = e_start + entry["size"]
        if e_start >= stop:
            entry["offset"] = str(e_start + delta)
        elif e_start < stop and e_stop > start and entry is not pre:
            raise ValueError("ASAR 条目区间重叠")

    if "integrity" in pre:
        info = pre["integrity"]
        block = info["blockSize"]
        if info.get("algorithm") != "SHA256" or block <= 0:
            raise ValueError("未知的 ASAR integrity 算法")
        info["hash"] = sha256_hex(new_pre)
        info["blocks"] = [sha256_hex(new_pre[i : i + block]) for i in range(0, len(new_pre), block)]
    pre["size"] = len(new_pre)

    header = json.dumps(tree, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    pad = (len(header) + 3) & ~3
    return struct.pack("<4I", 4, pad + 8, pad + 4, len(header)) + header + bytes(pad - len(header)) + new_payload


def build_splash_preview_html(assets: dict) -> str:
    import re
    css = build_theme_css()
    js = build_inject_js(assets).decode("utf-8")
    m = re.search(r"function showBootSplash\(\) \{[\s\S]*?\n  \}\n", js)
    if not m:
        raise RuntimeError("未找到 showBootSplash() 函数定义")
    fn = m.group(0)
    hero_js = f"let bootSplashActive = false, bootSplashEl = null; const ASSETS = {{ hero: {json.dumps(assets['hero'])} }};\n"
    return (
        '<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>Antigravity × Hakimi 星轨开机动画预览</title>'
        '<style>body{margin:0;background:#050510;color:#f6ead2;font-family:"Microsoft YaHei",system-ui,sans-serif;'
        'display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;min-height:100vh;}'
        '#replay{padding:12px 26px;border-radius:999px;border:1px solid #edd5a2;background:rgba(155,123,255,.22);'
        'color:#fff6e6;font-size:15px;cursor:pointer;transition:transform .15s,background .2s;}'
        '#replay:hover{background:rgba(155,123,255,.36);transform:scale(1.03);}'
        '.tip{font-size:12px;color:rgba(246,234,210,.55);}'
        + css
        + '</style></head><body>'
        '<button id="replay" onclick="sessionStorage.removeItem(\'hakimi_boot_splash_played\');showBootSplash()">✨ 重播星轨开机动画</button>'
        '<div class="tip">点击画面任意位置或按 Esc 可随时跳过</div>'
        '<script>'
        + hero_js
        + fn
        + '\nsessionStorage.removeItem("hakimi_boot_splash_played"); showBootSplash();</script></body></html>'
    )


def main():
    for _stream in (sys.stdout, sys.stderr):
        if hasattr(_stream, "reconfigure"):
            try:
                _stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
    action = sys.argv[1].lower() if len(sys.argv) > 1 else "install"
    explicit = sys.argv[2] if len(sys.argv) > 2 else None
    if action not in ("install", "uninstall", "status", "dry-run", "preview"):
        explicit = sys.argv[1]
        action = "install"

    if action == "preview":
        import webbrowser
        assets = load_assets()
        html = build_splash_preview_html(assets)
        out = Path(tempfile.gettempdir()) / "hakimi_boot_splash_preview.html"
        out.write_text(html, encoding="utf-8")
        print(f"✨ 已生成开机动画预览页：{out}")
        if explicit != "--no-open":
            webbrowser.open(out.as_uri())
        return

    target = find_asar(explicit)
    print(f"目标客户端：{target}")
    before = target.read_bytes()

    if action == "status":
        transform_asar(before, "status")
        return

    inject_js = b""
    if action in ("install", "dry-run"):
        assets = load_assets()
        inject_js = build_inject_js(assets)
        print(f"星轨动态皮肤注入包已就绪：{len(inject_js) / 1024:.1f} KB")

    if action == "dry-run":
        installed = transform_asar(before, "install", inject_js=inject_js)
        reinstalled = transform_asar(installed, "install", inject_js=inject_js)
        assert reinstalled == installed, "重复安装非幂等！"
        restored = transform_asar(installed, "uninstall")
        orig_clean = transform_asar(before, "uninstall")
        assert restored == orig_clean, "卸载后未能逐字节还原干净 app.asar！"
        print("DRY-RUN 全部校验通过：")
        print(f"  - 安装后总体积: {len(installed) / 1024:.1f} KB")
        print("  - 幂等性校验: PASS")
        print("  - 已有补丁保留: PASS")
        print("  - 卸载 100% 逐字节无损还原: PASS")
        return

    after = transform_asar(before, action, inject_js=inject_js)
    if before == after:
        print("已是目标状态，无需重复写入。")
        return

    backup = target.with_suffix(".asar.hakimi-bak")
    if action == "install" and (not backup.exists() or (BEGIN not in before and STICKER_MARKER not in before)):
        backup.write_bytes(before)
        print(f"已自动备份当前版本原版到：{backup}")

    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as f:
        tmp = Path(f.name)
    try:
        tmp.write_bytes(after)
        if tmp.read_bytes() != after or transform_asar(after, action, inject_js=inject_js) != after:
            raise ValueError("写入校验失败，已中止")
        os.replace(tmp, target)
    finally:
        tmp.unlink(missing_ok=True)

    if action == "install":
        print("✨ 哈基米星轨动态皮肤安装完成！重新打开 Antigravity 即可生效。")
    else:
        print("✨ 已 100% 无损卸载皮肤！重新打开 Antigravity 即可恢复原版。")


if __name__ == "__main__":
    try:
        main()
    except PermissionError as e:
        sys.exit(f"写入失败（文件被占用）：请先完全退出 Antigravity（含右下角托盘图标）后再运行！\n详情：{e}")
    except Exception as e:
        sys.exit(f"操作未执行：{e}")
