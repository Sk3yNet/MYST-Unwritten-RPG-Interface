"""Draws The Clockwork Orchard's map, book cover and preview. Run: python3 campaigns/clockwork-orchard/source/build.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "tools"))
from layout import A, MapSpec, cover, preview, render  # noqa: E402

ORCHARD = MapSpec(
    "orchard", "orchard", "Tamsenne – The Clockwork Orchard", "Theme: Seasons • Rule: Every year must rest", seed=31,
    areas=[
        A("glade", "disc", 190, 600, rx=85, ry=34, props=[("obelisk", 0, -4)]),
        A("village", "slab", 330, 450, w=240, d=105, props=[("house", -70, 0), ("house", 60, -10), ("stall", -5, 30)]),
        A("beehouse", "disc", 170, 330, rx=78, ry=34, props=[("house", 0, 6, .9), ("tree", 50, 0, .7)]),
        A("sundial", "disc", 470, 255, rx=100, ry=42, props=[("tree", -70, -4, .8), ("tree", 72, -6, .8), ("obelisk", 0, 6, .8)]),
        A("gearhouse", "slab", 650, 410, w=210, d=100, walls=True, props=[("gear", -45, 10), ("gear", 40, 14, .8)]),
        A("orrery", "tower", 800, 265, rx=80, ry=34, tower=(28, 100)),
        A("fallow", "ground", 820, 610, rx=130, ry=48, top="#8f7f5e", props=[("stump", 0, 0)]),
    ],
    links=[("glade", "village", "path"), ("village", "beehouse", "path"), ("village", "sundial", "path"),
           ("village", "gearhouse", "path"), ("sundial", "orrery"), ("gearhouse", "orrery"),
           ("gearhouse", "fallow", "path")],
)

COVER = ('<circle cx="100" cy="100" r="70"/><circle cx="100" cy="100" r="18"/>'
         + "".join(f'<path d="M100 30 V12" transform="rotate({a} 100 100)"/>' for a in range(0, 360, 30))
         + '<path d="M100 100 L100 46"/><path d="M100 100 L138 120"/>'
         '<path d="M82 64 Q100 40 118 64 Q100 74 82 64 Z"/><path d="M100 64 V82"/>')

if __name__ == "__main__":
    render(ROOT, [ORCHARD])
    cover(ROOT / "handouts" / "cover.svg", COVER)
    preview(ROOT / "handouts" / "preview.svg", ORCHARD)
