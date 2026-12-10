"""Draws The Echoing Deep's map, book cover and preview. Run: python3 campaigns/echoing-deep/source/build.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "tools"))
from layout import A, MapSpec, cover, preview, render  # noqa: E402

CAVES = MapSpec(
    "caves", "crystal", "Iresh – The Singing Caves", "Theme: Memory • Rule: Every sound is kept", seed=73,
    areas=[
        A("pool", "disc", 150, 600, rx=85, ry=34, top="#4f6f8a", props=[("pool", 0, 2, 1.5)]),
        A("gallery", "disc", 330, 430, rx=120, ry=46, props=[("crystal", -70, -6, .9), ("crystal", 65, -4, .9),
                                                            ("crystal", 0, -18, .7)]),
        A("camp", "slab", 140, 260, w=190, d=90, props=[("tent", -40, 6), ("lamp", 40, 6, .8), ("book", 0, 24, .7)]),
        A("shells", "disc", 560, 600, rx=110, ry=40, props=[("stump", -30, 0, .9), ("stump", 40, 4, .8)]),
        A("organ", "slab", 530, 300, w=220, d=95, walls=True,
          props=[("crystal", -75, 10, 1.1), ("crystal", -25, 10, 1.3), ("crystal", 25, 10, 1.3), ("crystal", 75, 10, 1.1)]),
        A("lake", "disc", 860, 205, rx=105, ry=42, top="#2f4b6e", props=[("pool", 0, 0, 2.2)]),
        A("still", "disc", 840, 560, rx=90, ry=36, top="#a9a6c4", props=[("obelisk", 0, -4, .8)]),
    ],
    links=[("pool", "gallery"), ("gallery", "camp"), ("gallery", "shells"), ("gallery", "organ"),
           ("organ", "lake", "rope"), ("shells", "still", "path"), ("organ", "still")],
)

COVER = ('<path d="M100 30 L118 90 L100 170 L82 90 Z"/><path d="M60 70 L72 110 L60 150 L48 110 Z"/>'
         '<path d="M140 70 L152 110 L140 150 L128 110 Z"/>'
         '<path d="M30 100 Q24 110 30 120 M20 90 Q8 110 20 130 M170 100 Q176 110 170 120 M180 90 Q192 110 180 130"/>')

if __name__ == "__main__":
    render(ROOT, [CAVES])
    cover(ROOT / "handouts" / "cover.svg", COVER)
    preview(ROOT / "handouts" / "preview.svg", CAVES)
