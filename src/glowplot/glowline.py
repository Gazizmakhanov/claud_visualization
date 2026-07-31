"""glowline: a luminous line chart.

The signature move here is the *glow*: the line is stroked several times,
each pass wider and fainter than the last, so it reads as light bleeding
into the dark canvas instead of a flat pen stroke. Below the curve, a
vertical gradient fades the aurora color to transparent, giving the line
a sense of mass without a heavy solid fill.
"""

from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch

from .chart import Chart
from .theme import AURORA, apply_theme


def _add_gradient_fill(ax, x, y, color, *, alpha=0.35):
    """Fill under (x, y) with a vertical fade from `color` to transparent."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)

    # A tall image of the color at varying opacity: opaque at the top
    # (the curve) fading to nothing at the baseline.
    from matplotlib.colors import to_rgb

    r, g, b = to_rgb(color)
    grad = np.empty((256, 1, 4))
    grad[:, 0, 0] = r
    grad[:, 0, 1] = g
    grad[:, 0, 2] = b
    grad[:, 0, 3] = np.linspace(alpha, 0.0, 256)[:, None][:, 0]

    xmin, xmax = x.min(), x.max()
    ymin, ymax = 0.0, y.max()
    im = ax.imshow(
        grad,
        aspect="auto",
        extent=[xmin, xmax, ymin, ymax],
        origin="upper",
        zorder=1,
    )

    # Clip the gradient image to the area under the curve.
    verts = np.column_stack([np.r_[x, x[::-1]], np.r_[y, np.zeros_like(y)]])
    clip = Path(verts)
    patch = PathPatch(clip, transform=ax.transData, facecolor="none", edgecolor="none")
    ax.add_patch(patch)
    im.set_clip_path(patch)


def glowline(
    x,
    y=None,
    *,
    color: str = AURORA.ramp[0],
    title: str | None = None,
    label: str | None = None,
    glow: int = 6,
    figsize: tuple[float, float] = (8, 4.5),
) -> Chart:
    """Plot ``y`` against ``x`` as a glowing aurora line.

    Parameters
    ----------
    x, y
        The data. Pass a single sequence to plot it against its index.
    color
        The line's core color (defaults to aurora teal).
    glow
        How many blur passes to stack; higher = softer, brighter halo.
    """
    if y is None:
        y = np.asarray(x, dtype=float)
        x = np.arange(len(y))
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)

    fig, ax = plt.subplots(figsize=figsize)
    apply_theme(fig, ax)

    # Build the glow by stacking wider, fainter strokes underneath the core.
    for i in range(glow, 0, -1):
        ax.plot(
            x, y,
            color=color,
            linewidth=2 + i * 2.5,
            alpha=0.06,
            solid_capstyle="round",
            zorder=2,
        )
    # The crisp core line on top.
    ax.plot(x, y, color=color, linewidth=2.2, solid_capstyle="round",
            zorder=3, label=label)

    _add_gradient_fill(ax, x, y, color)

    # A single bright dot on the final point — a small focal accent.
    ax.scatter([x[-1]], [y[-1]], s=40, color=color, zorder=4,
               edgecolors=AURORA.background, linewidths=1.5)

    ax.margins(x=0.02)
    ax.set_ylim(bottom=0)
    if title:
        ax.set_title(title, color=AURORA.text, fontsize=14,
                     fontweight="bold", loc="left", pad=12)
    if label:
        leg = ax.legend(loc="upper left", frameon=False)
        for txt in leg.get_texts():
            txt.set_color(AURORA.text)

    fig.tight_layout()
    return Chart(fig, ax)
