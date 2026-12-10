"""Declarative map layouts: describe areas and the paths between them, get an illustrated 3/4-view map.

Uses the same drawing kit as The Concordance's maps (concordance/source/maps.py) and adds more terrains and props.
An adventure's source/build.py lists its maps and calls `render(module_dir, MAPS)`, which writes each map SVG and
copies every area's outline into the adventure's campaign.yaml.

    A("glade", "disc", 300, 560, rx=90, ry=40, props=[("tree", -40, -10)])
    A("hall", "slab", 400, 200, w=220, d=110, walls=True)
    MapSpec("orchard", "orchard", "Title", "Subtitle", seed=3, areas=[...], links=[("glade", "hall", "path")])
"""
from __future__ import annotations

import importlib.util
import math
import re
from dataclasses import dataclass, field
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "concordance_maps", Path(__file__).resolve().parents[1] / "concordance" / "source" / "maps.py")
cm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cm)

Map, THEMES, INK, W, H = cm.Map, cm.THEMES, cm.INK, cm.W, cm.H
ellipse_pts, rect_pts = cm.ellipse_pts, cm.rect_pts

THEMES.update({
    "orchard":  {"bg": "#6f7d3a", "bg2": "#4c5a26", "top": "#d2c49a", "side": "#8f7c55", "trim": "#7a3b22",
                 "fog": "#c9c48f", "banner": "#4b3a16", "accent": "#e8b34a"},
    "cavern":   {"bg": "#2a1c16", "bg2": "#120b08", "top": "#8a7a68", "side": "#4e4236", "trim": "#2c241c",
                 "fog": "#3a2a22", "banner": "#3c2414", "accent": "#ffb45a"},
    "desert":   {"bg": "#e0bf84", "bg2": "#b98a4e", "top": "#d8c4a0", "side": "#9b7d58", "trim": "#7a3e1e",
                 "fog": "#ecd9b0", "banner": "#6b3a17", "accent": "#7fd3e0"},
    "interior": {"bg": "#2e2a26", "bg2": "#1a1714", "top": "#9d9282", "side": "#5d5448", "trim": "#3a332a",
                 "fog": "#2c2824", "banner": "#33291e", "accent": "#e8c06a"},
    "storm":    {"bg": "#34404c", "bg2": "#161d24", "top": "#8e959a", "side": "#4f575d", "trim": "#2b3136",
                 "fog": "#5a6672", "banner": "#1f2a35", "accent": "#bfe6ff"},
    "crystal":  {"bg": "#1d1a33", "bg2": "#0b0a17", "top": "#7d7a92", "side": "#454159", "trim": "#2a2740",
                 "fog": "#2b2746", "banner": "#25204a", "accent": "#9ef0ff"},
    "void":     {"bg": "#efe6d0", "bg2": "#d9ccab", "top": "#d6cbb0", "side": "#958566", "trim": "#4a3c28",
                 "fog": "#f6f1e4", "banner": "#2e2418", "accent": "#2a1d10"},
})


# ---------------------------------------------------------------------------------------------------------------
# Terrain
# ---------------------------------------------------------------------------------------------------------------
def _sky(m):
    m.base.append(f'<rect width="{W}" height="{H}" fill="url(#{m.p}-sky)"/>')


def orchard_terrain(m):
    r = m.rng
    _sky(m)
    m.base.append(f'<rect width="{W}" height="{H}" filter="url(#{m.p}-tex)" opacity=".35"/>')
    for row in range(9):  # rows of fruit trees
        y = 110 + row * 66
        for k in range(15):
            x = -20 + k * 72 + (row % 2) * 36 + r.uniform(-8, 8)
            s = r.uniform(17, 24)
            m.base.append(f'<circle cx="{x + 5:.0f}" cy="{y + 8:.0f}" r="{s:.0f}" fill="#1c2410" opacity=".45"/>'
                          f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{s:.0f}" fill="#57702c" stroke="#2a3614"/>'
                          f'<circle cx="{x - 5:.0f}" cy="{y - 6:.0f}" r="{s * .55:.0f}" fill="#7d9a3e" opacity=".7"/>')
            for _ in range(3):
                m.base.append(f'<circle cx="{x + r.uniform(-s * .6, s * .6):.0f}" cy="{y + r.uniform(-s * .6, s * .6):.0f}" '
                              f'r="2.6" fill="{r.choice(["#d8742c", "#e0b03a", "#c9472e"])}"/>')


def cavern_terrain(m):
    r = m.rng
    _sky(m)
    m.base.append(f'<rect width="{W}" height="{H}" filter="url(#{m.p}-tex)" opacity=".6"/>')
    m.base.append(f'<path d="M-20 560 C 200 520, 420 640, 640 590 S 900 560, 1020 600 L1020 720 L-20 720 Z" fill="#3a1d0c"/>'
                  f'<path d="M-20 600 C 200 560, 420 680, 640 630 S 900 600, 1020 640 L1020 720 L-20 720 Z" fill="#ff8a2a" '
                  f'opacity=".35" filter="url(#{m.p}-glow)"/>'
                  f'<path d="M-20 600 C 200 560, 420 680, 640 630 S 900 600, 1020 640 L1020 720 L-20 720 Z" '
                  f'fill="url(#{m.p}-ripples)"/>')
    for _ in range(45):  # stalagmites and rubble
        x, y, s = r.uniform(0, W), r.uniform(90, 560), r.uniform(8, 22)
        m.base.append(f'<path d="M{x - s:.0f} {y:.0f} L{x:.0f} {y - s * 2.2:.0f} L{x + s:.0f} {y:.0f} Z" fill="#3a2e26" stroke="#120b08"/>')
    for _ in range(30):  # distant city lights
        m.base.append(f'<circle cx="{r.uniform(0, W):.0f}" cy="{r.uniform(90, 540):.0f}" r="{r.uniform(1, 2.4):.1f}" '
                      f'fill="#ffcf7a" opacity=".7"/>')


def desert_terrain(m):
    r = m.rng
    _sky(m)
    m.base.append(f'<rect width="{W}" height="{H}" filter="url(#{m.p}-tex)" opacity=".3"/>')
    for k in range(14):  # dunes: long crescents with a lit and a shadowed face
        x, y, s = r.uniform(-60, W), 100 + k * 44 + r.uniform(-10, 10), r.uniform(120, 260)
        m.base.append(f'<path d="M{x:.0f} {y:.0f} Q{x + s * .5:.0f} {y - 40:.0f} {x + s:.0f} {y:.0f} Q{x + s * .55:.0f} {y - 14:.0f} {x:.0f} {y:.0f} Z" '
                      f'fill="#f1d49a" opacity=".8"/><path d="M{x + s * .5:.0f} {y - 22:.0f} Q{x + s * .75:.0f} {y - 10:.0f} {x + s:.0f} {y:.0f}" '
                      f'fill="none" stroke="#a87a44" stroke-width="2" opacity=".6"/>')
    for _ in range(40):  # glass shards catching the sun
        x, y = r.uniform(0, W), r.uniform(100, H)
        m.base.append(f'<path d="M{x:.0f} {y:.0f} l6 -12 l5 12 Z" fill="#9fe3ea" stroke="#3f8c96" opacity=".85"/>')


def interior_terrain(m):
    r = m.rng
    _sky(m)
    m.base.append(f'<rect width="{W}" height="{H}" filter="url(#{m.p}-tex)" opacity=".7"/>')
    for x in range(0, W, 50):  # the bedrock floor, cut in blocks
        m.base.append(f'<line x1="{x}" y1="78" x2="{x}" y2="{H}" stroke="#000" stroke-width="1" opacity=".18"/>')
    for y in range(100, H, 50):
        m.base.append(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#000" stroke-width="1" opacity=".18"/>')
    for _ in range(20):
        m.base.append(f'<circle cx="{r.uniform(0, W):.0f}" cy="{r.uniform(100, H):.0f}" r="{r.uniform(20, 50):.0f}" '
                      f'fill="#e8c06a" opacity=".04"/>')


def storm_terrain(m):
    r = m.rng
    _sky(m)
    m.base.append(f'<rect width="{W}" height="{H}" fill="url(#{m.p}-ripples)" opacity=".8"/>')
    m.base.append(f'<rect width="{W}" height="{H}" filter="url(#{m.p}-clouds)" opacity=".35"/>')
    for _ in range(16):  # sea stacks
        x, y, s = r.uniform(0, W), r.uniform(120, H), r.uniform(12, 30)
        m.base.append(f'<path d="M{x - s:.0f} {y:.0f} L{x - s * .5:.0f} {y - s * 1.8:.0f} L{x + s * .4:.0f} {y - s * 1.5:.0f} '
                      f'L{x + s:.0f} {y:.0f} Z" fill="#2b3136" stroke="#0e1215"/><ellipse cx="{x:.0f}" cy="{y:.0f}" '
                      f'rx="{s * 1.3:.0f}" ry="{s * .35:.0f}" fill="none" stroke="#dbe8f0" opacity=".45"/>')
    for _ in range(4):  # lightning
        x = r.uniform(60, W - 60)
        pts = [(x, 80)]
        for _ in range(5):
            pts.append((pts[-1][0] + r.uniform(-30, 30), pts[-1][1] + r.uniform(30, 60)))
        d = "M" + " L".join(f"{a:.0f} {b:.0f}" for a, b in pts)
        m.base.append(f'<path d="{d}" fill="none" stroke="#bfe6ff" stroke-width="7" opacity=".3" filter="url(#{m.p}-glow)"/>'
                      f'<path d="{d}" fill="none" stroke="#f2fbff" stroke-width="2"/>')


def crystal_terrain(m):
    r = m.rng
    _sky(m)
    m.base.append(f'<rect width="{W}" height="{H}" filter="url(#{m.p}-tex)" opacity=".5"/>')
    for _ in range(60):  # crystal clusters glowing in the dark
        x, y, s = r.uniform(0, W), r.uniform(100, H), r.uniform(8, 26)
        c = r.choice(["#9ef0ff", "#c9a8ff", "#7fd6c9"])
        m.base.append(f'<circle cx="{x:.0f}" cy="{y - s:.0f}" r="{s * 1.4:.0f}" fill="{c}" opacity=".08" filter="url(#{m.p}-glow)"/>')
        for k in (-1, 0, 1):
            m.base.append(f'<path d="M{x + k * s * .5:.0f} {y:.0f} l{-s * .2:.0f} {-s * (1.4 - abs(k) * .4):.0f} '
                          f'l{s * .2:.0f} {-s * .3:.0f} l{s * .2:.0f} {s * .3:.0f} l{-s * .2:.0f} {s * (1.4 - abs(k) * .4):.0f} Z" '
                          f'fill="{c}" opacity=".55" stroke="#0b0a17" stroke-width=".8"/>')


def void_terrain(m):
    r = m.rng
    _sky(m)
    m.base.append(f'<rect width="{W}" height="{H}" filter="url(#{m.p}-tex)" opacity=".25"/>')
    for y in range(110, H, 28):  # ruled lines of an unwritten page
        m.base.append(f'<line x1="40" y1="{y}" x2="{W - 40}" y2="{y}" stroke="#7d93ad" stroke-width=".8" opacity=".35"/>')
    m.base.append(f'<line x1="90" y1="80" x2="90" y2="{H}" stroke="#b5574a" stroke-width="1.2" opacity=".4"/>')
    for _ in range(26):  # stray ink: half-formed words and crossings-out
        x, y = r.uniform(60, W - 120), r.uniform(110, H - 20)
        w = r.uniform(30, 110)
        d = f"M{x:.0f} {y:.0f} " + " ".join(f"q{w / 8:.0f} {r.uniform(-8, 8):.0f} {w / 4:.0f} 0" for _ in range(4))
        m.base.append(f'<path d="{d}" fill="none" stroke="#2a1d10" stroke-width="1.3" opacity="{r.uniform(.15, .45):.2f}"/>')


TERRAIN = {"orchard": orchard_terrain, "cavern": cavern_terrain, "desert": desert_terrain,
           "interior": interior_terrain, "storm": storm_terrain, "crystal": crystal_terrain, "void": void_terrain,
           "ice": cm.ice_terrain, "fire": cm.fire_terrain, "air": cm.air_terrain, "earth": cm.earth_terrain,
           "water": cm.water_terrain, "hub": cm.hub_terrain}


# ---------------------------------------------------------------------------------------------------------------
# Props: small details standing on an area, drawn at (x, y) = where they touch the ground
# ---------------------------------------------------------------------------------------------------------------
def prop(m, kind, x, y, s=1.0):
    t = m.t
    if kind == "tree":
        return (f'<rect x="{x - 3 * s:g}" y="{y - 26 * s:g}" width="{6 * s:g}" height="{26 * s:g}" fill="#5a3b1e" stroke="{INK}"/>'
                f'<circle cx="{x:g}" cy="{y - 36 * s:g}" r="{20 * s:g}" fill="#4f7d33" stroke="#1a2e10" stroke-width="1.5"/>'
                f'<circle cx="{x - 6 * s:g}" cy="{y - 42 * s:g}" r="{10 * s:g}" fill="#7da84a" opacity=".7"/>'
                f'<circle cx="{x + 7 * s:g}" cy="{y - 32 * s:g}" r="{3 * s:g}" fill="#e0b03a"/>'
                f'<circle cx="{x - 8 * s:g}" cy="{y - 30 * s:g}" r="{3 * s:g}" fill="#d8742c"/>')
    if kind == "pool":
        return (f'<ellipse cx="{x:g}" cy="{y:g}" rx="{34 * s:g}" ry="{14 * s:g}" fill="#2d6f86" stroke="{INK}" stroke-width="2"/>'
                f'<ellipse cx="{x - 6 * s:g}" cy="{y - 3 * s:g}" rx="{16 * s:g}" ry="{5 * s:g}" fill="#bfe0ee" opacity=".35"/>')
    if kind == "tent":
        return (f'<path d="M{x - 26 * s:g} {y:g} L{x:g} {y - 34 * s:g} L{x + 26 * s:g} {y:g} Z" fill="#b89a6a" stroke="{INK}" stroke-width="2"/>'
                f'<path d="M{x:g} {y - 34 * s:g} L{x + 26 * s:g} {y:g} L{x + 6 * s:g} {y:g} Z" fill="#000" opacity=".2"/>')
    if kind == "gear":
        teeth = "".join(f'<rect x="{x - 3 * s:g}" y="{y - 30 * s:g}" width="{6 * s:g}" height="{8 * s:g}" fill="#b48a3c" stroke="{INK}" '
                        f'transform="rotate({a} {x:g} {y - 12 * s:g})"/>' for a in range(0, 360, 30))
        return (teeth + f'<circle cx="{x:g}" cy="{y - 12 * s:g}" r="{18 * s:g}" fill="#c49a45" stroke="{INK}" stroke-width="2"/>'
                f'<circle cx="{x:g}" cy="{y - 12 * s:g}" r="{6 * s:g}" fill="#5a3b1e" stroke="{INK}"/>')
    if kind == "lamp":
        return (f'<line x1="{x:g}" y1="{y:g}" x2="{x:g}" y2="{y - 34 * s:g}" stroke="{INK}" stroke-width="{2.5 * s:g}"/>'
                f'<circle cx="{x:g}" cy="{y - 38 * s:g}" r="{14 * s:g}" fill="#ffcf7a" opacity=".35" filter="url(#{m.p}-glow)"/>'
                f'<rect x="{x - 5 * s:g}" y="{y - 44 * s:g}" width="{10 * s:g}" height="{12 * s:g}" rx="2" fill="#ffd27a" stroke="{INK}"/>')
    if kind == "crystal":
        return "".join(f'<path d="M{x + dx * s:g} {y:g} l{-6 * s:g} {-h * s:g} l{6 * s:g} {-10 * s:g} l{6 * s:g} {10 * s:g} '
                       f'l{-6 * s:g} {h * s:g} Z" fill="#9ef0ff" opacity=".85" stroke="#0b0a17"/>'
                       for dx, h in ((-12, 20), (0, 34), (12, 24)))
    if kind == "obelisk":
        return (f'<path d="M{x - 9 * s:g} {y:g} L{x - 6 * s:g} {y - 58 * s:g} L{x:g} {y - 68 * s:g} L{x + 6 * s:g} {y - 58 * s:g} '
                f'L{x + 9 * s:g} {y:g} Z" fill="{t["side"]}" stroke="{INK}" stroke-width="2"/>'
                f'<path d="M{x:g} {y - 68 * s:g} L{x + 6 * s:g} {y - 58 * s:g} L{x + 9 * s:g} {y:g} L{x + 2 * s:g} {y:g} Z" fill="#000" opacity=".2"/>'
                f'<circle cx="{x:g}" cy="{y - 40 * s:g}" r="{3 * s:g}" fill="{t["accent"]}"/>')
    if kind == "bell":
        return (f'<path d="M{x - 18 * s:g} {y - 44 * s:g} H{x + 18 * s:g}" stroke="{INK}" stroke-width="{3 * s:g}"/>'
                f'<path d="M{x - 12 * s:g} {y - 12 * s:g} Q{x - 12 * s:g} {y - 40 * s:g} {x:g} {y - 40 * s:g} Q{x + 12 * s:g} {y - 40 * s:g} '
                f'{x + 12 * s:g} {y - 12 * s:g} Z" fill="#c49a45" stroke="{INK}" stroke-width="2"/>')
    if kind == "house":
        return (f'<rect x="{x - 22 * s:g}" y="{y - 26 * s:g}" width="{44 * s:g}" height="{26 * s:g}" fill="{t["side"]}" stroke="{INK}" stroke-width="2"/>'
                f'<path d="M{x - 28 * s:g} {y - 24 * s:g} L{x:g} {y - 46 * s:g} L{x + 28 * s:g} {y - 24 * s:g} Z" fill="{t["trim"]}" stroke="{INK}" stroke-width="2"/>'
                f'<rect x="{x - 5 * s:g}" y="{y - 16 * s:g}" width="{10 * s:g}" height="{16 * s:g}" fill="#2a1d10"/>'
                f'<rect x="{x + 9 * s:g}" y="{y - 20 * s:g}" width="{7 * s:g}" height="{7 * s:g}" fill="#ffd27a"/>')
    if kind == "stall":
        return (f'<rect x="{x - 20 * s:g}" y="{y - 16 * s:g}" width="{40 * s:g}" height="{16 * s:g}" fill="#6b4a2a" stroke="{INK}"/>'
                f'<path d="M{x - 24 * s:g} {y - 16 * s:g} L{x - 18 * s:g} {y - 30 * s:g} H{x + 18 * s:g} L{x + 24 * s:g} {y - 16 * s:g} Z" '
                f'fill="{m.rng.choice(["#a8432c", "#3f6f8a", "#c49a45", "#5d7a3a"])}" stroke="{INK}"/>'
                f'<circle cx="{x - 8 * s:g}" cy="{y - 22 * s:g}" r="{3 * s:g}" fill="#ffd27a"/><circle cx="{x + 8 * s:g}" cy="{y - 22 * s:g}" r="{3 * s:g}" fill="#ffd27a"/>')
    if kind == "rod":
        return (f'<line x1="{x:g}" y1="{y:g}" x2="{x:g}" y2="{y - 70 * s:g}" stroke="#2b3136" stroke-width="{4 * s:g}"/>'
                f'<line x1="{x:g}" y1="{y:g}" x2="{x:g}" y2="{y - 70 * s:g}" stroke="#c49a45" stroke-width="{1.5 * s:g}"/>'
                f'<circle cx="{x:g}" cy="{y - 72 * s:g}" r="{5 * s:g}" fill="#bfe6ff"/>'
                f'<circle cx="{x:g}" cy="{y - 72 * s:g}" r="{12 * s:g}" fill="#bfe6ff" opacity=".3" filter="url(#{m.p}-glow)"/>')
    if kind == "lens":
        return (f'<line x1="{x:g}" y1="{y:g}" x2="{x:g}" y2="{y - 20 * s:g}" stroke="{INK}" stroke-width="{3 * s:g}"/>'
                f'<ellipse cx="{x:g}" cy="{y - 34 * s:g}" rx="{10 * s:g}" ry="{16 * s:g}" fill="#9fe3ea" opacity=".8" stroke="#c49a45" stroke-width="3"/>'
                f'<ellipse cx="{x - 3 * s:g}" cy="{y - 38 * s:g}" rx="{3 * s:g}" ry="{7 * s:g}" fill="#fff" opacity=".7"/>')
    if kind == "book":
        return (f'<rect x="{x - 8 * s:g}" y="{y - 22 * s:g}" width="{16 * s:g}" height="{22 * s:g}" fill="{t["side"]}" stroke="{INK}"/>'
                f'<path d="M{x - 14 * s:g} {y - 22 * s:g} L{x:g} {y - 26 * s:g} L{x + 14 * s:g} {y - 22 * s:g} L{x + 14 * s:g} {y - 30 * s:g} '
                f'L{x:g} {y - 34 * s:g} L{x - 14 * s:g} {y - 30 * s:g} Z" fill="#f1e8d4" stroke="{INK}"/>'
                f'<circle cx="{x:g}" cy="{y - 30 * s:g}" r="{16 * s:g}" fill="{t["accent"]}" opacity=".25" filter="url(#{m.p}-glow)"/>')
    if kind == "shelf":
        return "".join(f'<rect x="{x - 30 * s + i * 12 * s:g}" y="{y - 30 * s:g}" width="{10 * s:g}" height="{30 * s:g}" '
                       f'fill="{c}" stroke="{INK}" stroke-width=".8"/>'
                       for i, c in enumerate(["#7a3b22", "#3f5a6a", "#6b5a2a", "#4a2e4a", "#7a3b22"]))
    if kind == "stump":
        return "".join(f'<ellipse cx="{x + dx * s:g}" cy="{y + dy * s:g}" rx="{7 * s:g}" ry="{3 * s:g}" fill="#a08a64" stroke="{INK}"/>'
                       f'<path d="M{x + (dx - 7) * s:g} {y + dy * s:g} v{6 * s:g} h{14 * s:g} v{-6 * s:g}" fill="#5a4630" stroke="{INK}"/>'
                       for dx, dy in ((-40, -6), (-10, 10), (25, -12), (48, 8), (5, -20)))
    if kind == "blank":  # an unwritten patch: the page showing through
        return (f'<ellipse cx="{x:g}" cy="{y:g}" rx="{40 * s:g}" ry="{18 * s:g}" fill="#f6f1e4" stroke="#2a1d10" '
                f'stroke-dasharray="3 5" stroke-width="1.2"/>')
    raise ValueError(kind)


# ---------------------------------------------------------------------------------------------------------------
# Areas and maps
# ---------------------------------------------------------------------------------------------------------------
@dataclass
class A:
    id: str
    kind: str            # disc | slab | tower | ground
    x: float             # disc/tower/ground: centre; slab: left
    y: float             # disc/tower/ground: centre; slab: top
    rx: float = 80
    ry: float = 36
    w: float = 200
    d: float = 110
    h: float = 18        # platform height
    walls: bool = False
    tower: tuple | None = None    # (radius, height) for a tower standing on the platform
    props: list = field(default_factory=list)   # (kind, dx, dy[, scale]) from the area's centre
    top: str | None = None

    def centre(self):
        if self.kind == "slab":
            return self.x + self.w / 2, self.y + self.d / 2
        return self.x, self.y

    def outline(self):
        if self.kind == "slab":
            pad = 26 if self.walls else 6
            return rect_pts(self.x - 6, self.y - pad, self.w + 12, self.d + self.h + pad + 8)
        if self.kind == "tower":
            r, hgt = self.tower
            return _union_pts(self.x, self.y, self.rx, self.ry, self.h, top=self.y - hgt - r * 2.2)
        return ellipse_pts(self.x, self.y + self.h / 2, self.rx + 6, self.ry + self.h / 2 + 6)


def _union_pts(cx, cy, rx, ry, h, top):
    """A platform's ellipse with a tall tower above it: a keyhole outline."""
    pts = []
    for i in range(14):
        a = 2 * math.pi * i / 14
        x, y = cx + (rx + 6) * math.cos(a), cy + h / 2 + (ry + h / 2 + 6) * math.sin(a)
        if y < cy and abs(x - cx) < rx * .45:
            y = min(y, top)
        pts.append(f"{x:.0f},{y:.0f}")
    return " ".join(pts)


@dataclass
class MapSpec:
    id: str
    theme: str
    title: str
    subtitle: str
    seed: int
    areas: list
    links: list          # (a, b) or (a, b, style): style walk | rope | path | stair
    extra: list = field(default_factory=list)   # always-visible scenery: (kind, x, y[, scale])


def _link(m, a: A, b: A, style: str) -> str:
    (x1, y1), (x2, y2) = a.centre(), b.centre()
    if style == "path":
        d = f"M{x1:g} {y1:g} Q{(x1 + x2) / 2 + (y2 - y1) * .15:g} {(y1 + y2) / 2 - (x2 - x1) * .15:g} {x2:g} {y2:g}"
        return (f'<path d="{d}" fill="none" stroke="#000" stroke-width="20" opacity=".2" filter="url(#{m.p}-blur)"/>'
                f'<path d="{d}" fill="none" stroke="#7a5e3a" stroke-width="15" stroke-linecap="round"/>'
                f'<path d="{d}" fill="none" stroke="#c9ad7a" stroke-width="10" stroke-linecap="round"/>'
                f'<path d="{d}" fill="none" stroke="#7a5e3a" stroke-width="2" stroke-dasharray="2 9" opacity=".7"/>')
    return m.walk([(x1, y1), (x2, y2)], width=18 if style == "rope" else 22, rope=style == "rope")


def build(spec: MapSpec, numbers: dict[str, int]) -> Map:
    m = Map(spec.id, spec.theme, spec.title, spec.subtitle, spec.seed)
    m.numbers = numbers
    TERRAIN[spec.theme](m)
    for item in spec.extra:
        m.base.append(prop(m, *item))
    by_id = {a.id: a for a in spec.areas}
    order = list(numbers)
    m.paths = {}
    for a in spec.areas:
        body = []
        # a path belongs to whichever of its two ends comes later, so it appears with the area it leads to;
        # paths are drawn under every platform (see _svg)
        m.paths[a.id] = "".join(_link(m, by_id[p], by_id[q], style)
                                for p, q, style in ((*ln, "walk")[:3] for ln in spec.links)
                                if a.id in (p, q) and order.index(a.id) == max(order.index(p), order.index(q)))
        if a.kind == "disc" or a.kind == "tower":
            body.append(m.disc(a.x, a.y, a.rx, a.ry, a.h, top=a.top))
        elif a.kind == "slab":
            if a.walls:
                body.append(m.walls(a.x, a.y, a.w, a.d))
            body.append(m.slab(a.x, a.y, a.w, a.d, a.h, top=a.top))
        elif a.kind == "ground":
            body.append(f'<ellipse cx="{a.x:g}" cy="{a.y:g}" rx="{a.rx:g}" ry="{a.ry:g}" fill="{a.top or m.t["top"]}" '
                        f'opacity=".55" stroke="{INK}" stroke-width="1.5" stroke-dasharray="6 6"/>')
        for pr in sorted(a.props, key=lambda p: p[2]):
            cx, cy = a.centre()
            body.append(prop(m, pr[0], cx + pr[1], cy + pr[2], *(pr[3:] or [1.0])))
        if a.kind == "tower":
            r, hgt = a.tower
            body.append(m.tower(a.x, a.y + 4, r, hgt))
        mx, my = a.centre()
        if a.kind == "tower":
            mx += a.rx * .55
        my += a.d * .32 if a.kind == "slab" else a.ry * .35
        m.area(a.id, a.outline(), "".join(body), (mx, my))
    return m


def _svg(m) -> str:
    """Like Map.svg, in three layers: paths, then platforms, then numbered markers, each inside its area's group."""
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" data-fog="{m.t["fog"]}" data-legend="on">',
             m.defs(), "".join(m.base), f'<rect width="{W}" height="{H}" fill="url(#{m.p}-vig)"/>']
    for layer in ("paths", "body", "marker"):
        for aid, (body, marker) in m.areas.items():
            g = {"paths": m.paths.get(aid, ""), "body": body, "marker": marker}[layer]
            if g:
                parts.append(f'<g data-area="{aid}">{g}</g>')
    parts.append(m.banner())
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def render(module_dir: Path, specs: list[MapSpec]) -> None:
    """Write every map's SVG and sync each area's shape into campaign.yaml (areas keep the YAML's order)."""
    import yaml
    camp = yaml.safe_load((module_dir / "campaign.yaml").read_text(encoding="utf-8"))
    files = {mp["id"]: mp["file"] for mp in camp["maps"]}
    shapes = {}
    for spec in specs:
        order = [a["id"] for mp in camp["maps"] if mp["id"] == spec.id for a in mp["areas"]]
        assert set(order) == {a.id for a in spec.areas}, (spec.id, set(order) ^ {a.id for a in spec.areas})
        m = build(spec, {aid: i + 1 for i, aid in enumerate(order)})
        m.areas = {aid: m.areas[aid] for aid in order}
        out = module_dir / files[spec.id]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(_svg(m), encoding="utf-8")
        shapes[spec.id] = m.shapes
    _sync(module_dir / "campaign.yaml", shapes)


def _sync(path: Path, shapes: dict) -> None:
    lines = path.read_text(encoding="utf-8").split("\n")
    in_maps, cur_map, cur_area = False, None, None
    for i, ln in enumerate(lines):
        if ln.startswith("maps:"):
            in_maps = True
            continue
        if in_maps and re.match(r"^\S", ln) and not ln.startswith("#"):
            in_maps = False
        if not in_maps:
            continue
        mm = re.match(r"^  - id: (\S+)", ln)
        if mm:
            cur_map, cur_area = mm.group(1), None
            continue
        ma = re.match(r"^      - id: (\S+)", ln)
        if ma:
            cur_area = ma.group(1)
            continue
        if cur_map in shapes and cur_area in shapes[cur_map] and re.match(r"^        shape: ", ln):
            lines[i] = f'        shape: "{shapes[cur_map][cur_area]}"'
    path.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------------------------------------------
# The lobby book: cover logo and the linking-panel preview
# ---------------------------------------------------------------------------------------------------------------
def cover(path: Path, emblem: str, gold: str = "#f3d68e") -> None:
    """The logo tooled into the book's cover: gold line art in a 200x200 box (the lobby draws the leather)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200"><g fill="none" stroke="{gold}" '
                    f'stroke-width="4" stroke-linecap="round" stroke-linejoin="round">{emblem}</g></svg>\n',
                    encoding="utf-8")


def preview(path: Path, spec: MapSpec) -> None:
    """What the Linking panel shows in the lobby: the Age's landscape, without areas, words or numbers."""
    m = Map(spec.id + "pv", spec.theme, "", "", spec.seed + 1)
    TERRAIN[spec.theme](m)
    for item in spec.extra:
        m.base.append(prop(m, *item))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 80 {W} {H - 80}">{m.defs()}{"".join(m.base)}'
                    f'<rect width="{W}" height="{H}" fill="url(#{m.p}-vig)"/></svg>\n', encoding="utf-8")
