"""glowhist: a histogram in the glowplot aesthetic.

Bins are drawn as bars on the dark canvas, each colored by its height
along the aurora ramp — short bars sit at the cool teal end, tall bars
glow violet-pink — so the distribution's shape reads as a gradient. A
soft halo behind the bars gives the same luminous feel as glowline.
"""

from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt

from .chart import Chart
from .theme import AURORA, AURORA_CMAP, apply_theme


def glowhist(
    data,
    *,
    bins: int = 12,
    title: str | None = None,
    label: str | None = None,
    figsize: tuple[float, float] = (8, 4.5),
) -> Chart:
    """Plot the distribution of ``data`` as an aurora-colored histogram.

    Parameters
    ----------
    data
        A sequence of numbers to bin.
    bins
        Number of equal-width bins.
    """
    data = np.asarray(data, dtype=float)
    if data.size == 0:
        raise ValueError("glowhist needs at least one value")

    counts, edges = np.histogram(data, bins=bins)
    centers = (edges[:-1] + edges[1:]) / 2
    width = (edges[1] - edges[0]) * 0.9

    # Map each bar's height onto the aurora ramp (taller -> further along).
    peak = counts.max() if counts.max() > 0 else 1
    colors = AURORA_CMAP(counts / peak)

    fig, ax = plt.subplots(figsize=figsize)
    apply_theme(fig, ax)

    # A soft halo: the same bars, fatter and faint, drawn underneath.
    ax.bar(centers, counts, width=width * 1.05, color=colors,
           alpha=0.18, zorder=1, linewidth=0)
    # The crisp bars on top.
    ax.bar(centers, counts, width=width, color=colors,
           edgecolor=AURORA.background, linewidth=1.2, zorder=2,
           label=label)

    ax.set_ylim(bottom=0)
    ax.margins(x=0.02)
    if title:
        ax.set_title(title, color=AURORA.text, fontsize=14,
                     fontweight="bold", loc="left", pad=12)
    if label:
        leg = ax.legend(loc="upper right", frameon=False)
        for txt in leg.get_texts():
            txt.set_color(AURORA.text)

    fig.tight_layout()
    return Chart(fig, ax)
