"""
Question: Which decade had the worst inflation in the US?
Dataset: US Bureau of Labor Statistics CPI-U (via datasets/cpi-us on GitHub)  https://github.com/datasets/cpi-us
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"cpi.csv": "https://raw.githubusercontent.com/datasets/cpi-us/main/data/cpiai.csv"}


def analyze(raw_dir, out_dir):
    c = pd.read_csv(Path(raw_dir) / "cpi.csv", parse_dates=["Date"])
    c["year"] = c.Date.dt.year
    a = c.groupby("year").Index.mean()
    full = a[a.index <= a.index.max() - (0 if c.Date.dt.month.iloc[-1] == 12 else 1)]  # complete years only
    last_full = int(full.index.max())
    rows = []
    for d in range(1920, last_full // 10 * 10 + 1, 10):
        e = min(d + 10, last_full)
        rows.append({"decade": f"{d}s", "rise_pct": int(round((a[e] / a[d] - 1) * 100)),
                     "per_year": round(float(((a[e] / a[d]) ** (1 / (e - d)) - 1) * 100), 1), "years": e - d})
    worst = max(rows, key=lambda r: r["per_year"])
    calm = min((r for r in rows if r["per_year"] > 0), key=lambda r: r["per_year"])
    facts = {
        "question": "Which decade had the worst inflation in the US?",
        "source": "US Bureau of Labor Statistics, CPI-U (via datasets/cpi-us)",
        "source_short": "US BLS consumer price index (CPI-U)",
        "source_url": "https://www.bls.gov/cpi/",
        "data_years": f"1920-{last_full}", "filters_short": "US prices, all items, yearly averages",
        "last_full_year": last_full, "years_since_1913": int(c.Date.dt.year.max()) - 1913, "decades": rows,
        "worst": worst, "calmest": calm,
        "deflation_decades": [r["decade"] for r in rows if r["per_year"] < 0],
        "review_flags": [f"2020s: only {rows[-1]['years']} years so far, so that average can still change"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    pd.DataFrame(rows).rename(columns={"decade": "Decade", "rise_pct": "Prices rose (%)", "per_year": "Average per year (%)",
                                       "years": "Years"}).to_csv(out / "data_table.csv", index=False)
    return facts
