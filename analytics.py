"""Supply chain analytics on generated sample data (stdlib only).

Generates deterministic sample orders, computes KPIs (on-time %,
average lead time, late orders by supplier/region) and renders an
HTML report with inline SVG bar charts — no external dependencies.
"""
from __future__ import annotations

import csv
import random
import statistics
from collections import Counter, defaultdict
from pathlib import Path

SUPPLIERS = ["AlphaParts", "BetaLogistics", "GammaSupply", "DeltaFreight"]
REGIONS = ["London", "Midlands", "North", "Scotland", "Wales"]


def generate_orders(n: int = 500, seed: int = 42) -> list[dict]:
    rng = random.Random(seed)
    orders = []
    for i in range(1, n + 1):
        supplier = rng.choice(SUPPLIERS)
        promised = rng.randint(2, 7)
        delay_bias = {"AlphaParts": 0, "BetaLogistics": 1,
                      "GammaSupply": 0, "DeltaFreight": 2}[supplier]
        actual = max(1, promised + rng.choice([-2, -1, -1, 0, 0, 1]) + delay_bias)
        orders.append({
            "order_id": i, "supplier": supplier, "region": rng.choice(REGIONS),
            "promised_days": promised, "actual_days": actual,
            "units": rng.randint(10, 500),
            "unit_cost_gbp": round(rng.uniform(2, 50), 2),
            "on_time": actual <= promised,
        })
    return orders


def write_csv(orders: list[dict], path: str | Path) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(orders[0]))
        writer.writeheader()
        writer.writerows(orders)


def kpis(orders: list[dict]) -> dict:
    if not orders:
        raise ValueError("no orders")
    late_by_supplier = Counter(o["supplier"] for o in orders if not o["on_time"])
    total_by_supplier = Counter(o["supplier"] for o in orders)
    spend_by_region: dict[str, float] = defaultdict(float)
    for o in orders:
        spend_by_region[o["region"]] += o["units"] * o["unit_cost_gbp"]
    return {
        "orders": len(orders),
        "on_time_pct": round(100 * sum(o["on_time"] for o in orders) / len(orders), 1),
        "avg_lead_days": round(statistics.mean(o["actual_days"] for o in orders), 2),
        "late_orders": sum(1 for o in orders if not o["on_time"]),
        "supplier_on_time_pct": {
            s: round(100 * (1 - late_by_supplier[s] / total_by_supplier[s]), 1)
            for s in SUPPLIERS if total_by_supplier[s]},
        "spend_by_region_gbp": {r: round(v, 2) for r, v in sorted(spend_by_region.items())},
    }


def _bar_chart(title: str, data: dict, unit: str = "") -> str:
    peak = max(data.values()) or 1
    rows = "".join(
        f'<div class="row"><span>{k}</span><div class="bar" '
        f'style="width:{100 * v / peak:.0f}%"></div><b>{v}{unit}</b></div>'
        for k, v in data.items())
    return f"<h2>{title}</h2>{rows}"


def render_html(stats: dict) -> str:
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>Supply Chain Analytics Dashboard</title><style>
body{{font-family:system-ui,sans-serif;margin:2rem;max-width:760px}}
.row{{display:flex;align-items:center;gap:.5rem;margin:.3rem 0}}
.row span{{width:140px}}.bar{{height:18px;background:#2563eb;border-radius:3px;min-width:2px}}
.kpis{{display:flex;gap:1rem;flex-wrap:wrap}}.kpi{{background:#eff6ff;padding:1rem;border-radius:8px}}
</style></head><body><h1>Supply Chain Analytics Dashboard</h1>
<div class="kpis">
<div class="kpi"><b>{stats['orders']}</b><br>Orders</div>
<div class="kpi"><b>{stats['on_time_pct']}%</b><br>On time</div>
<div class="kpi"><b>{stats['avg_lead_days']}</b><br>Avg lead days</div>
<div class="kpi"><b>{stats['late_orders']}</b><br>Late orders</div></div>
{_bar_chart('On-time % by supplier', stats['supplier_on_time_pct'], '%')}
{_bar_chart('Spend by region (GBP)', stats['spend_by_region_gbp'])}
<p><small>Sample generated data for portfolio demonstration.</small></p>
</body></html>"""


def main() -> None:
    orders = generate_orders()
    stats = kpis(orders)
    out = Path(__file__).resolve().parent.parent
    write_csv(orders, out / "data" / "orders.csv")
    (out / "docs" / "dashboard.html").write_text(render_html(stats), encoding="utf-8")
    print(stats)


if __name__ == "__main__":
    main()
