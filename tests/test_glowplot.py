"""Tests for glowplot.

matplotlib is used in a non-interactive ('Agg') backend so these run
headless in CI. We check the public API produces valid figures with the
expected structure, rather than pixel-comparing images.
"""

import matplotlib
matplotlib.use("Agg")

import numpy as np
import pytest

import glowplot as ap


def test_version_and_exports():
    assert ap.__version__ == "0.2.0"
    assert callable(ap.glowline)
    assert callable(ap.glowhist)
    assert callable(ap.radial_bars)


def test_glowhist_bins_into_bars():
    chart = ap.glowhist([1, 2, 2, 3, 3, 3, 4, 5, 5], bins=5, title="Dist")
    # Two bar() calls (halo + crisp) => 2 bars per bin.
    assert len(chart.ax.patches) == 5 * 2
    chart.close()


def test_glowhist_rejects_empty():
    with pytest.raises(ValueError):
        ap.glowhist([])


def test_glowline_returns_chart_with_line():
    chart = ap.glowline([3, 7, 4, 9, 6, 11], title="Signups", label="new users")
    # Core line + glow passes all live on the axes.
    assert len(chart.ax.get_lines()) >= 2
    assert chart.fig is not None
    chart.close()


def test_glowline_two_arg_form():
    x = np.linspace(0, 10, 50)
    y = np.sin(x) + 2
    chart = ap.glowline(x, y)
    assert chart.ax.get_lines()  # at least the core line
    chart.close()


def test_glowline_baseline_is_zero():
    chart = ap.glowline([5, 2, 8])
    assert chart.ax.get_ylim()[0] == 0
    chart.close()


def test_radial_bars_creates_one_patch_per_value():
    cats = ["Mon", "Tue", "Wed", "Thu"]
    vals = [12, 19, 8, 15]
    chart = ap.radial_bars(cats, vals, title="Week")
    # matplotlib's polar bar() yields one patch per bar.
    assert len(chart.ax.patches) == len(vals)
    chart.close()


def test_radial_bars_rejects_empty():
    with pytest.raises(ValueError):
        ap.radial_bars([], [])


def test_save_writes_a_file(tmp_path):
    out = tmp_path / "chart.png"
    ap.glowline([1, 2, 3]).save(str(out))
    assert out.exists() and out.stat().st_size > 0
