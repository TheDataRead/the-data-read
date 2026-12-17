"""
Question: When were the hottest years on record?
Dataset: NASA GISTEMP global temperature anomalies (vs 1951-1980), via datasets/global-temp  https://github.com/datasets/global-temp
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"temp.csv": "https://raw.githubusercontent.com/datasets/global-temp/main/data/annual.csv"}


def analyze(raw_dir, out_dir):
    t = pd.read_csv(Path(raw_dir) / "temp.csv")
    g = t[t.Source == "GISTEMP"].set_index("Year").Mean.sort_index()
    start, end = int(g.index.min()), int(g.index.max())
    top10 = g.sort_values(ascending=False).head(10)
    earliest = int(top10.index.min())
    facts = {
        "question": "When were the hottest years on record?",
        "source": "NASA GISTEMP v4 global surface temperature (via datasets/global-temp)",
        "source_short": "NASA GISTEMP (global average)",
        "source_url": "https://github.com/datasets/global-temp",
        "data_years": f"{start}-{end}", "filters_short": "vs 1951-1980 average",
        "start_year": start, "end_year": end, "n_years": end - start + 1,
        "top10": [{"year": int(y), "anom": round(float(v), 2)} for y, v in top10.items()],
        "top10_since": earliest, "top_n": 10, "recent_span": end - earliest + 1,
        "missing_since": [int(y) for y in range(earliest, end + 1) if y not in top10.index],
        "first_above_1": int(g[g >= 1].index.min()),
        "review_flags": ["Baseline: anomalies are measured against the 1951-1980 average, not pre-industrial times"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    g.rename("Anomaly vs 1951-1980 (C)").to_csv(out / "data_table.csv", index_label="Year")
    return facts
