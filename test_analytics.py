import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.analytics import generate_orders, kpis, render_html


def test_generation_is_deterministic():
    assert generate_orders(50) == generate_orders(50)
    assert len(generate_orders(500)) == 500


def test_kpis_ranges():
    stats = kpis(generate_orders(500))
    assert stats["orders"] == 500
    assert 0 <= stats["on_time_pct"] <= 100
    assert stats["late_orders"] == 500 - round(stats["on_time_pct"] * 5)
    assert set(stats["supplier_on_time_pct"]) <= {
        "AlphaParts", "BetaLogistics", "GammaSupply", "DeltaFreight"}


def test_empty_orders_rejected():
    with pytest.raises(ValueError):
        kpis([])


def test_html_report_contains_kpis():
    html = render_html(kpis(generate_orders(100)))
    assert "Supply Chain Analytics Dashboard" in html and "On-time % by supplier" in html
