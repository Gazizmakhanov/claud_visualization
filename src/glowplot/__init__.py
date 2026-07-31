"""glowplot — luminous, dark-canvas charts built on matplotlib.

A tiny visualization library with one job: make good-looking charts that
share a single aurora-borealis aesthetic, with almost no styling code on
your side.

    import glowplot as ap

    ap.glowline([3, 7, 4, 9, 6, 11], title="Signups").save("signups.png")
    ap.glowhist([1, 2, 2, 3, 3, 3, 4], title="Distribution").save("dist.png")
    ap.radial_bars(["Mon", "Tue", "Wed"], [12, 19, 8]).save("week.png")
"""

from .glowline import glowline
from .glowhist import glowhist
from .radial import radial_bars
from .chart import Chart
from .theme import AURORA, AURORA_CMAP, Palette, apply_theme

__version__ = "0.2.0"

__all__ = [
    "glowline",
    "glowhist",
    "radial_bars",
    "Chart",
    "AURORA",
    "AURORA_CMAP",
    "Palette",
    "apply_theme",
    "__version__",
]
