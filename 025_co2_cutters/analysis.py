"""
Question: Which big emitters have cut CO2 the most from their peak?
Dataset: Our World in Data, CO2 dataset (Global Carbon Project)  https://github.com/owid/co2-data
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"co2.csv": "https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv"}
MIN_PEAK = 300  # million tonnes a year at peak
SINCE = 1950


def analyze(raw_dir, out_dir):
    co = pd.read_csv(Path(raw_dir) / "co2.csv")
    c = co[co.iso_code.notna() & ~co.iso_code.astype(str).str.startswith("OWID")]
    end = int(c.dropna(subset=["co2"]).year.max())
    rows = []
    for n, g in c.groupby("country"):
        s = g.set_index("year").co2.dropna()
        s = s[s.index >= SINCE]
        if len(s) == 0 or end not in s.index or s.max() < MIN_PEAK:
            continue
        py = int(s.idxmax())
        rows.append({"country": n, "peak_year": py, "peak": int(round(s.max())), "now": int(round(s[end])),
                     "change": round(float((s[end] / s.max() - 1) * 100))})
    rows.sort(key=lambda r: r["change"])
    w = co[co.country == "World"].set_index("year").co2
    by = {r["country"]: r for r in rows}
    facts = {
        "question": "Which big emitters have cut CO2 the most from their peak?",
        "source": "Our World in Data, CO2 dataset (Global Carbon Project)",
        "source_short": "Our World in Data (Global Carbon Project)",
        "source_url": "https://github.com/owid/co2-data",
        "data_years": f"{SINCE}-{end}", "filters_short": f"countries that peaked above {MIN_PEAK} Mt a year",
        "end_year": end, "min_peak": MIN_PEAK, "n_countries": len(rows),
        "top": rows[:6],
        "us": by["United States"], "japan": by["Japan"],
        "at_peak_now": [r["country"] for r in rows if r["peak_year"] == end],
        "world_end": round(float(w[end]) / 1000, 1), "world_record": int(w.idxmax()) == end,
        "review_flags": ["Some of the biggest cuts: came after economic collapse or war, not only climate policy",
                         f"{end}: figures are preliminary estimates"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    pd.DataFrame(rows).rename(columns={"country": "Country", "peak_year": "Peak year", "peak": "Peak CO2 (Mt)",
                                       "now": f"CO2 {end} (Mt)", "change": "Change from peak (%)"}).to_csv(out / "data_table.csv", index=False)
    return facts
