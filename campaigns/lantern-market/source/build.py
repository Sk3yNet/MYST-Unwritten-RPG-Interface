"""Draws The Lantern Market's map, book cover and preview. Run: python3 campaigns/lantern-market/source/build.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "tools"))
from layout import A, MapSpec, cover, preview, render  # noqa: E402

MARKET = MapSpec(
    "market", "cavern", "The Lower Ward – Lantern Night", "D'ni, the cavern city • by the glowing lake", seed=44,
    areas=[
        A("steps", "disc", 170, 590, rx=80, ry=32, props=[("lamp", -40, 0), ("lamp", 40, 0)]),
        A("row", "slab", 300, 420, w=270, d=100, props=[("stall", -85, 10), ("stall", -20, -14), ("stall", 50, 12),
                                                        ("stall", 100, -16), ("lamp", 125, 20)]),
        A("teahouse", "disc", 165, 320, rx=78, ry=33, props=[("house", 0, 4), ("lamp", 52, 4, .8)]),
        A("kiln", "disc", 470, 235, rx=85, ry=36, props=[("house", -10, 4), ("lamp", 50, 6)]),
        A("alley", "slab", 650, 440, w=170, d=80, props=[("stall", -30, 0), ("lamp", 45, 4, .8)]),
        A("guild", "slab", 690, 200, w=230, d=100, walls=True, props=[("lamp", -80, 0), ("lamp", 80, 0), ("book", 0, 14)]),
        A("shrine", "tower", 880, 560, rx=72, ry=30, tower=(22, 80)),
    ],
    links=[("steps", "row"), ("row", "teahouse"), ("row", "kiln"), ("row", "alley"), ("kiln", "guild"),
           ("alley", "guild"), ("alley", "shrine")],
)

COVER = ('<path d="M100 22 V40"/><path d="M78 40 H122"/><path d="M72 52 Q100 36 128 52 L122 140 Q100 152 78 140 Z"/>'
         '<path d="M84 58 L80 132 M100 54 V146 M116 58 L120 132"/><path d="M82 150 H118 L112 168 H88 Z"/>'
         '<path d="M100 78 Q88 98 100 118 Q112 98 100 78 Z"/>')

if __name__ == "__main__":
    render(ROOT, [MARKET])
    cover(ROOT / "handouts" / "cover.svg", COVER)
    preview(ROOT / "handouts" / "preview.svg", MARKET)
