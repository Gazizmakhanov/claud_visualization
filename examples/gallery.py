"""Render the example charts shown in the README.

    python examples/gallery.py

Writes glowline.png and radial.png into examples/.
"""

import os

import numpy as np

import auroraplot as ap

HERE = os.path.dirname(__file__)


def main():
    # Glow line: a smooth-ish signup curve.
    x = np.linspace(0, 12, 60)
    y = 6 + 4 * np.sin(x / 2) + x * 0.6
    ap.glowline(x, y, title="Weekly signups", label="new users").save(
        os.path.join(HERE, "glowline.png")
    )

    # Radial bars: traffic by day of week.
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    visits = [820, 932, 901, 934, 1290, 1330, 1120]
    ap.radial_bars(days, visits, title="Visits by day").save(
        os.path.join(HERE, "radial.png")
    )

    print("Wrote glowline.png and radial.png to", HERE)


if __name__ == "__main__":
    main()
