"""Draws Stormreach's map, book cover and preview. Run: python3 campaigns/stormreach/source/build.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "tools"))
from layout import A, MapSpec, cover, preview, render  # noqa: E402

REACH = MapSpec(
    "reach", "storm", "Vehnar – The Reach", "Theme: Power • Rule: What you take, the storm takes back", seed=61,
    areas=[
        A("landing", "disc", 170, 600, rx=80, ry=32, props=[("lamp", -45, 0, .8)]),
        A("catwalk", "slab", 300, 470, w=250, d=55, h=12, props=[("rod", -90, 0, .6), ("rod", 0, 0, .6), ("rod", 90, 0, .6)]),
        A("quarters", "slab", 110, 250, w=200, d=95, walls=True, props=[("house", -30, 8), ("lamp", 55, 8, .8)]),
        A("capacitor", "slab", 630, 440, w=230, d=100, walls=True,
          props=[("crystal", -70, 12, .8), ("crystal", -20, 12, .8), ("crystal", 30, 12, .8), ("crystal", 80, 12, .8)]),
        A("rods", "disc", 480, 250, rx=105, ry=44, props=[("rod", -60, -8), ("rod", -20, 10), ("rod", 25, -12),
                                                         ("rod", 60, 8), ("rod", 0, -24)]),
        A("beacon", "tower", 820, 285, rx=75, ry=32, tower=(24, 100)),
        A("cellar", "disc", 850, 610, rx=78, ry=32, top="#5d7d8c", props=[("pool", 0, 4, 1.4), ("book", 20, -2, .8)]),
    ],
    links=[("landing", "catwalk"), ("catwalk", "quarters", "rope"), ("catwalk", "capacitor"),
           ("quarters", "rods", "rope"), ("capacitor", "rods"), ("rods", "beacon", "rope"), ("capacitor", "cellar")],
)

COVER = ('<path d="M108 20 L72 104 H102 L84 180 L134 84 H104 Z"/><path d="M40 60 Q70 30 100 46 Q130 26 160 56"/>'
         '<path d="M30 150 Q60 136 90 150 M118 150 Q146 136 172 150"/>')

if __name__ == "__main__":
    render(ROOT, [REACH])
    cover(ROOT / "handouts" / "cover.svg", COVER)
    preview(ROOT / "handouts" / "preview.svg", REACH)
