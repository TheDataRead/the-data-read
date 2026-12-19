"""
Long video L04: 113 years of US prices: the worst years, the years prices fell, and the 2020s.
Dataset: US Bureau of Labor Statistics CPI-U (via datasets/cpi-us on GitHub)  https://github.com/datasets/cpi-us
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"cpi.csv": "https://raw.githubusercontent.com/datasets/cpi-us/main/data/cpiai.csv"}
HALVINGS = [1913, 1950, 1980]


AS_OF = "2026-09-01"  # raise together with the script to refresh


def analyze(raw_dir, out_dir):
    c = pd.read_csv(Path(raw_dir) / "cpi.csv", parse_dates=["Date"])
    c = c[c.Date <= AS_OF].reset_index(drop=True)  # pinned: the script quotes these numbers
    c["year"] = c.Date.dt.year
    last = c.iloc[-1]
    month = last.Date.strftime("%B %Y")
    a_all = c.groupby("year").Index.mean()
    full_end = int(last.Date.year) - (0 if last.Date.month == 12 else 1)
    a = a_all[a_all.index <= full_end]
    infl = ((a / a.shift(1) - 1) * 100).dropna()
    r1 = lambda x: round(float(x), 1)
    year_ago = float(c[c.Date == last.Date - pd.DateOffset(years=1)].Index.iloc[0])
    decades = []
    for d in range(1920, full_end // 10 * 10 + 1, 10):
        e = min(d + 10, full_end)
        decades.append({"decade": f"{d}s", "rise_pct": int(round((a[e] / a[d] - 1) * 100)),
                        "per_year": r1(((a[e] / a[d]) ** (1 / (e - d)) - 1) * 100), "years": e - d})
    halvings = []
    for y0 in HALVINGS:
        y1 = a[a >= 2 * a[y0]].index.min()
        if pd.notna(y1):
            halvings.append({"from": y0, "to": int(y1), "years": int(y1) - y0})
    recent = {int(y): r1(infl[y]) for y in range(2019, full_end + 1)}
    y22 = int(infl[infl.index < 2022][infl[infl.index < 2022] >= infl[2022]].index.max())
    facts = {
        "question": "How have US prices changed since 1913?",
        "source": "US Bureau of Labor Statistics, CPI-U (via datasets/cpi-us)",
        "source_short": "US BLS consumer price index (CPI-U)",
        "source_url": "https://www.bls.gov/cpi/",
        "data_years": f"1913-{last.Date.year}", "filters_short": "US prices, all items",
        "first_year": 1913, "span_years": int(last.Date.year) - 1913, "yoy_months": 12, "full_end": full_end, "latest_month": month, "n_years": int(len(infl)),
        "dollar_1913_now": round(float(last.Index / a_all[1913]), 2),
        "worst": [{"year": int(y), "pct": r1(v)} for y, v in infl.sort_values(ascending=False).head(6).items()],
        "deflation": [{"year": int(y), "pct": r1(v)} for y, v in infl.sort_values().head(3).items()],
        "n_deflation": int((infl < 0).sum()), "last_deflation": int(infl[infl < 0].index.max()),
        "n_over5": int((infl > 5).sum()), "median": r1(infl.median()),
        "decades": decades, "recent": recent, "y2022_highest_since": y22,
        "yoy_latest": r1((last.Index / year_ago - 1) * 100),
        "halvings": halvings,
        "series": {"year": [int(y) for y in infl.index], "infl": [r1(v) for v in infl]},
        "review_flags": ["CPI: measures an average basket of goods; your own costs may have risen faster or slower",
                         f"{month}: is the latest month available"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    pd.DataFrame({"Average CPI": a.round(2), "Inflation (%)": infl.round(1)}).to_csv(out / "data_table.csv", index_label="Year")
    return facts
