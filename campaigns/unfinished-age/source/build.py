"""Draws The Unfinished Age's maps, book cover and preview. Run: python3 campaigns/unfinished-age/source/build.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "tools"))
from layout import A, MapSpec, cover, preview, render  # noqa: E402

STUDY = MapSpec(
    "study", "interior", "Kerath's Study", "Upper Cavern • A sealed house in the old Writers' quarter", seed=81,
    areas=[
        A("door", "slab", 160, 590, w=200, d=80, props=[("lamp", -60, 4, .8), ("lamp", 60, 4, .8)]),
        A("study", "slab", 400, 400, w=260, d=120, walls=True, props=[("shelf", -80, 10), ("book", 20, 20), ("lamp", 90, 14, .8)]),
        A("cellar", "disc", 170, 270, rx=95, ry=38, top="#3c3a4a", props=[("pool", -20, 2, 1.1), ("pool", 30, 6, .7)]),
        A("library", "slab", 720, 250, w=240, d=100, walls=True, props=[("shelf", -70, 10), ("shelf", 0, 10), ("shelf", 70, 10)]),
        A("desk", "slab", 700, 560, w=210, d=100, walls=True, props=[("book", -20, 14, 1.2), ("lens", 50, 14, .8)]),
    ],
    links=[("door", "study"), ("study", "cellar"), ("study", "library"), ("study", "desk")],
)

DRAFT = MapSpec(
    "draft", "void", "Kerath's Draft", "Theme: Refuge • Rule: Only what is written is real", seed=82,
    areas=[
        A("stair", "disc", 150, 610, rx=80, ry=32, props=[("book", 0, 0, .9)]),
        A("village", "slab", 330, 420, w=250, d=110, props=[("house", -70, 8), ("house", 0, 0, .8), ("blank", 70, 6)]),
        A("bridge", "slab", 600, 600, w=260, d=50, h=12, props=[("lamp", -100, 0, .7)]),
        A("margin", "disc", 150, 250, rx=95, ry=38, props=[("tree", -30, 0, .8), ("blank", 35, 4)]),
        A("folly", "tower", 600, 270, rx=85, ry=34, tower=(26, 110)),
        A("sentence", "disc", 860, 400, rx=95, ry=40, top="#f6efdc", props=[("book", 0, 0, 1.3)]),
    ],
    links=[("stair", "village"), ("village", "bridge"), ("village", "margin", "path"), ("village", "folly"),
           ("folly", "sentence", "rope"), ("bridge", "sentence", "path")],
)

COVER = ('<rect x="46" y="40" width="108" height="128" rx="4"/><path d="M100 40 V168"/>'
         '<path d="M60 64 H90 M60 80 H88 M60 96 H84 M110 64 H140 M110 80 H126"/>'
         '<path d="M150 150 L176 28 L184 32 L160 154 Z M150 150 L148 166 L160 154"/>')

if __name__ == "__main__":
    render(ROOT, [STUDY, DRAFT])
    cover(ROOT / "handouts" / "cover.svg", COVER)
    preview(ROOT / "handouts" / "preview.svg", DRAFT)
