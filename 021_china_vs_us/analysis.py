"""
Question: Is China's economy catching up with the US?
Dataset: World Bank GDP (current US$), via datasets/gdp on GitHub  https://github.com/datasets/gdp
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"gdp.csv": "https://raw.githubusercontent.com/datasets/gdp/main/data/gdp.csv"}
YEARS = [1990, 2000, 2010, 2015, 2020]


def analyze(raw_dir, out_dir):
    g = pd.read_csv(Path(raw_dir) / "gdp.csv")
    cn = g[g["Country Code"] == "CHN"].set_index("Year").Value
    us = g[g["Country Code"] == "USA"].set_index("Year").Value
    r = (cn / us * 100).dropna()
    end = int(r.index.max())
    peak = int(r.idxmax())
    facts = {
        "question": "Is China's economy catching up with the US?",
        "source": "World Bank, GDP in current US dollars (via datasets/gdp)",
        "source_short": "World Bank GDP (current US$)",
        "source_url": "https://data.worldbank.org/indicator/NY.GDP.MKTP.CD",
        "data_years": f"{int(r.index.min())}-{end}", "filters_short": "China's GDP as % of US GDP",
        "end_year": end, "peak_year": peak, "peak_pct": int(round(r[peak])), "end_pct": int(round(r[end])),
        "points": [{"year": y, "pct": int(round(r[y]))} for y in YEARS],
        "cn_end_tn": round(float(cn[end]) / 1e12, 2), "us_end_tn": round(float(us[end]) / 1e12, 2),
        "cn_peak_tn": round(float(cn[peak]) / 1e12, 2), "us_peak_tn": round(float(us[peak]) / 1e12, 2),
        "series": {"year": [int(y) for y in r.index if y >= 1980], "pct": [round(float(v), 1) for y, v in r.items() if y >= 1980]},
        "review_flags": ["Exchange rates: GDP in US dollars moves with exchange rates; adjusted for prices (PPP), China is already bigger"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    pd.DataFrame({"China GDP (US$)": cn, "US GDP (US$)": us, "China as % of US": r.round(1)}).dropna() \
        .to_csv(out / "data_table.csv", index_label="Year")
    return facts
