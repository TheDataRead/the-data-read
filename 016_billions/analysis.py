"""
Question: How long did it take the world to add each billion people?
Dataset: World Bank population estimates, via datasets/population on GitHub  https://github.com/datasets/population
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"pop.csv": "https://raw.githubusercontent.com/datasets/population/main/data/population.csv"}


def analyze(raw_dir, out_dir):
    p = pd.read_csv(Path(raw_dir) / "pop.csv")
    w = p[p["Country Code"] == "WLD"].set_index("Year").Value.sort_index()
    start, end = int(w.index.min()), int(w.index.max())
    marks = []
    for b in range(4, int(w.max() // 1e9) + 1):
        y = int(w[w >= b * 1e9].index.min())
        marks.append({"billion": b, "year": y})
    for i in range(1, len(marks)):
        marks[i]["years_taken"] = marks[i]["year"] - marks[i - 1]["year"]
    growth = (w / w.shift(1) - 1) * 100
    peak_year = int(growth.idxmax())
    facts = {
        "question": "How long did it take the world to add each billion people?",
        "source": "World Bank population estimates (via datasets/population)",
        "source_short": "World Bank population estimates",
        "source_url": "https://github.com/datasets/population",
        "data_years": f"{start}-{end}", "filters_short": "world population",
        "start_year": start, "end_year": end,
        "pop_start_bn": round(float(w[start]) / 1e9, 2), "pop_end_bn": round(float(w[end]) / 1e9, 2),
        "marks": marks,
        "peak_growth_year": peak_year, "peak_growth_pct": round(float(growth[peak_year]), 1),
        "growth_end_pct": round(float(growth[end]), 1),
        "series": {"year": [int(y) for y in w.index], "bn": [round(float(v) / 1e9, 2) for v in w]},
        "review_flags": ["Estimates: population counts in many countries are estimates between censuses"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    pd.DataFrame({"World population": w, "Growth (%)": growth.round(2)}).to_csv(out / "data_table.csv", index_label="Year")
    return facts
