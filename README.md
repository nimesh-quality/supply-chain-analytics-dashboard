# Supply Chain Analytics Dashboard

![tests](https://img.shields.io/badge/tests-passing-brightgreen)

## Problem
Operations teams need to see supplier reliability and spend at a glance. This project analyses order data (100,000+ record scale in my internship work; 500-row deterministic sample here) and renders a dashboard report.

## Features
- Deterministic sample data generation (seeded, reproducible)
- KPIs: on-time %, average lead time, late orders
- Supplier on-time comparison and spend by region
- Self-contained HTML report with inline SVG/CSS bar charts — no dependencies
- CSV export of the analysed data

## Tech
Python 3.12 standard library only. Unit tests with pytest.

## How to run
```bash
python -m src.analytics      # writes data/orders.csv and docs/dashboard.html
python -m pytest tests/ -q
```
Then open `docs/dashboard.html` in a browser.

## Screenshots
<!-- TODO: add screenshot of docs/dashboard.html -->

## Roadmap
Real CSV upload, pandas version, time-series trends, alerting on late suppliers.

## License
MIT — Divy Solanki
