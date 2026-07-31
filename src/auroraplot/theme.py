"""Aurora theme: the palette and styling that give auroraplot its look.

Every chart in the library shares one visual identity so a deck of them
reads as a set. The colors are borrowed from the aurora borealis —
a deep night-sky canvas with luminous teal-to-violet ribbons of data on
top of it.
"""

from __future__ import annotations

from dataclasses import dataclass

from matplotlib.colors import LinearSegmentedColormap


@dataclass(frozen=True)
class Palette:
    """The fixed set of colors every auroraplot chart draws from."""

    background: str = "#0b1020"   # deep night sky
    panel: str = "#0e1428"        # a hair lighter, for framed panels
    grid: str = "#1b2440"         # low-contrast structure, never shouty
    text: str = "#e6ebf5"         # near-white, easy on a dark canvas
    muted: str = "#7d89a8"        # secondary labels, ticks

    # The signature aurora ramp: teal -> blue -> violet -> pink.
    ramp: tuple[str, ...] = ("#22d3ee", "#3b82f6", "#a855f7", "#f472b6")


AURORA = Palette()

# A continuous colormap built from the aurora ramp. Used to map a value
# (or a category's position) onto a glowing color.
AURORA_CMAP = LinearSegmentedColormap.from_list("aurora", list(AURORA.ramp))


def apply_theme(fig, ax, *, palette: Palette = AURORA) -> None:
    """Paint a figure/axes with the aurora identity.

    Kept deliberately minimal — dark canvas, faint grid, soft labels — so
    the data (and its glow) is the only thing that draws the eye.
    """
    fig.patch.set_facecolor(palette.background)
    ax.set_facecolor(palette.background)

    for spine in ax.spines.values():
        spine.set_visible(False)

    ax.tick_params(colors=palette.muted, length=0, labelsize=9)
    ax.grid(color=palette.grid, linewidth=0.8, alpha=0.6)
    ax.set_axisbelow(True)

    ax.title.set_color(palette.text)
    ax.xaxis.label.set_color(palette.muted)
    ax.yaxis.label.set_color(palette.muted)
