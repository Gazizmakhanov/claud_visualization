"""radial_bars: a circular bar chart.

Bars are laid out around a ring instead of along a baseline. That trades a
little precise comparability for a lot of visual rhythm — the eye follows
the sweep of the ring — which suits ranked or cyclical data (top-N lists,
hours of a day, months of a year). Each bar is colored by its position
along the aurora ramp, so the ring reads as one continuous gradient.
"""

from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt

from .chart import Chart
from .theme import AURORA, AURORA_CMAP


def radial_bars(
    categories,
    values,
    *,
    title: str | None = None,
    start: float = 90.0,
    gap: float = 0.12,
    figsize: tuple[float, float] = (6.5, 6.5),
) -> Chart:
    """Draw ``values`` as bars arranged around a circle.

    Parameters
    ----------
    categories
        Labels for each bar, printed just outside the ring.
    values
        Bar magnitudes; each maps to a bar length and to a color along
        the aurora ramp.
    start
        Angle (degrees) where the first bar begins; 90 puts it at the top.
    gap
        Fraction of each slot left as empty space between bars (0–1).
    """
    categories = list(categories)
    values = np.asarray(values, dtype=float)
    n = len(values)
    if n == 0:
        raise ValueError("radial_bars needs at least one value")

    fig, ax = plt.subplots(figsize=figsize, subplot_kw={"projection": "polar"})
    fig.patch.set_facecolor(AURORA.background)
    ax.set_facecolor(AURORA.background)

    slot = 2 * np.pi / n
    width = slot * (1 - gap)
    angles = np.deg2rad(start) - np.arange(n) * slot  # clockwise from `start`

    colors = AURORA_CMAP(np.linspace(0, 1, n))

    ax.bar(
        angles,
        values,
        width=width,
        color=colors,
        edgecolor=AURORA.background,
        linewidth=1.0,
        align="edge",
        zorder=3,
    )

    # Strip the polar chrome — no radial spokes, no r ticks, no frame.
    ax.set_theta_zero_location("E")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.spines["polar"].set_visible(False)
    ax.grid(False)

    # Category labels ringed just outside the bars.
    label_r = values.max() * 1.12
    for angle, cat in zip(angles + width / 2, categories):
        deg = np.rad2deg(angle) % 360
        ha = "left" if 90 < deg < 270 else "right"
        ax.text(
            angle, label_r, cat,
            color=AURORA.muted, fontsize=9,
            ha=ha, va="center", rotation=0,
        )

    if title:
        ax.set_title(title, color=AURORA.text, fontsize=14,
                     fontweight="bold", pad=24)

    fig.tight_layout()
    return Chart(fig, ax)
