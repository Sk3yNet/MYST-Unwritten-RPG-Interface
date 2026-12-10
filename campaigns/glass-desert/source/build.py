"""Draws The Glass Desert's maps, book cover and preview. Run: python3 campaigns/glass-desert/source/build.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "tools"))
from layout import A, MapSpec, cover, preview, render  # noqa: E402

DUNES = MapSpec(
    "dunes", "desert", "Iskaran – The Glass Road", "Theme: Light • Rule: What burns, remembers", seed=52,
    areas=[
        A("obelisk", "disc", 170, 600, rx=78, ry=32, props=[("obelisk", 0, -2)]),
        A("caravan", "ground", 400, 500, rx=120, ry=48, top="#e6cf9e", props=[("tent", -55, 0), ("tent", 10, -14),
                                                                              ("tent", 60, 8, .8)]),
        A("glassfield", "ground", 210, 320, rx=120, ry=50, top="#9fd3c9", props=[("crystal", -40, 6, .8), ("crystal", 45, -4, .7)]),
        A("oasis", "disc", 560, 270, rx=95, ry=40, top="#cdb98a", props=[("pool", 0, 4), ("tree", -60, -2, .8), ("tree", 62, 0, .8)]),
        A("lensarray", "ground", 790, 500, rx=140, ry=55, top="#e9d6a8",
          props=[("lens", -90, 10, .8), ("lens", -35, -10, .8), ("lens", 20, 14, .8), ("lens", 75, -6, .8), ("stump", 0, 30, .6)]),
        A("entrance", "disc", 820, 215, rx=85, ry=36, props=[("obelisk", -40, 0, .6), ("lens", 25, 0, 1.1)]),
    ],
    links=[("obelisk", "caravan", "path"), ("caravan", "glassfield", "path"), ("caravan", "oasis", "path"),
           ("caravan", "lensarray", "path"), ("oasis", "entrance", "path"), ("lensarray", "entrance", "path")],
)

OBSERVATORY = MapSpec(
    "observatory", "interior", "The Buried Observatory", "Beneath the Eye of Iskaran", seed=53,
    areas=[
        A("shaft", "disc", 180, 600, rx=75, ry=32, props=[("lamp", 40, 0, .8)]),
        A("gallery", "slab", 300, 410, w=270, d=100, props=[("lens", -90, 10, .8), ("lens", -30, 10, .8),
                                                            ("lens", 30, 10, .8), ("lens", 90, 10, .8)]),
        A("records", "slab", 90, 210, w=220, d=100, walls=True, props=[("shelf", -50, 10), ("shelf", 40, 10)]),
        A("focus", "disc", 560, 240, rx=110, ry=46, props=[("lens", 0, 10, 1.8)]),
        A("quarters", "slab", 690, 430, w=200, d=95, walls=True, props=[("tent", -40, 6, .7), ("tent", 40, 6, .7)]),
        A("link", "disc", 850, 215, rx=72, ry=30, props=[("book", 0, 4)]),
    ],
    links=[("shaft", "gallery"), ("gallery", "records"), ("gallery", "focus"), ("gallery", "quarters"),
           ("focus", "link")],
)

COVER = ('<circle cx="100" cy="100" r="26"/>'
         + "".join(f'<path d="M100 62 V30" transform="rotate({a} 100 100)"/>' for a in range(0, 360, 45))
         + '<path d="M20 160 Q60 140 100 160 T180 160"/><path d="M30 180 Q70 162 110 180 T190 178"/>'
         '<path d="M86 100 Q100 86 114 100 Q100 114 86 100 Z"/>')

if __name__ == "__main__":
    render(ROOT, [DUNES, OBSERVATORY])
    cover(ROOT / "handouts" / "cover.svg", COVER)
    preview(ROOT / "handouts" / "preview.svg", DUNES)
