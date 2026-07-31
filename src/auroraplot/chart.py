"""The Chart wrapper returned by every plotting function.

It's a thin, friendly handle around the underlying matplotlib figure and
axes so callers can `.save()` or `.show()` without importing matplotlib
themselves — but `.fig` / `.ax` are always there when you want to keep
customizing.
"""

from __future__ import annotations

import matplotlib.pyplot as plt

from .theme import AURORA


class Chart:
    """A finished auroraplot visualization."""

    def __init__(self, fig, ax):
        self.fig = fig
        self.ax = ax

    def save(self, path: str, *, dpi: int = 200) -> "Chart":
        """Write the chart to a file, preserving the dark background."""
        self.fig.savefig(
            path,
            dpi=dpi,
            facecolor=AURORA.background,
            bbox_inches="tight",
        )
        return self

    def show(self) -> "Chart":  # pragma: no cover - interactive only
        plt.show()
        return self

    def close(self) -> None:
        plt.close(self.fig)
