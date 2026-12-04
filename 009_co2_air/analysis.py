"""
Question: Is CO2 in the air rising faster?
Dataset: NOAA Mauna Loa annual mean CO2 (via datasets/co2-ppm on GitHub)  https://github.com/datasets/co2-ppm
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"ppm.csv": "https://raw.githubusercontent.com/datasets/co2-ppm/main/data/co2-annmean-mlo.csv"}


def analyze(raw_dir, out_dir):
    p = pd.read_csv(Path(raw_dir) / "ppm.csv").set_index("Year")["Mean"].sort_index()
    start, end = int(p.index.min()), int(p.index.max())
    rows = []
    for dec in range(1960, end // 10 * 10 + 1, 10):
        a, b = dec, min(dec + 10, end)
        if a in p.index and b in p.index:
            rows.append({"decade": f"{dec}s", "rise": round(float(p[b] - p[a]), 1), "per_year": round(float((p[b] - p[a]) / (b - a)), 1),
                         "years": b - a})
    facts = {
        "question": "Is CO2 in the air rising faster?",
        "source": "NOAA Global Monitoring Laboratory, Mauna Loa annual mean CO2 (via datasets/co2-ppm)",
        "source_short": "NOAA Mauna Loa (via datasets/co2-ppm)",
        "source_url": "https://gml.noaa.gov/ccgg/trends/",
        "data_years": f"{start}-{end}", "filters_short": "annual mean, parts per million",
        "start_year": start, "end_year": end,
        "ppm_start": round(float(p[start]), 1), "ppm_end": round(float(p[end]), 1),
        "rise_total": round(float(p[end] - p[start]), 1),
        "rise_pct": round(float((p[end] / p[start] - 1) * 100)),
        "decades": rows,
        "first_rate": rows[0]["per_year"], "last_rate": rows[-1]["per_year"],
        "rate_multiple": round(rows[-1]["per_year"] / rows[0]["per_year"], 1),
        "last_full_rate": rows[-2]["per_year"] if rows[-1]["years"] < 10 else rows[-1]["per_year"],
        "series": {"year": [int(y) for y in p.index], "ppm": [round(float(v), 1) for v in p]},
        "review_flags": [f"{rows[-1]['decade']}: only {rows[-1]['years']} years so far, so that rate can still change"]
        if rows[-1]["years"] < 10 else [],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    p.rename("CO2 (ppm)").to_csv(out / "data_table.csv", index_label="Year")
    return facts
