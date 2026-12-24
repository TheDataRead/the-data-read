"""
Question: What happened to Japan's share of the world economy?
Dataset: World Bank GDP (current US$), via datasets/gdp on GitHub  https://github.com/datasets/gdp
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"gdp.csv": "https://raw.githubusercontent.com/datasets/gdp/main/data/gdp.csv"}
YEARS = [1960, 1970, 1980, 1994, 2010, 2023]


def analyze(raw_dir, out_dir):
    g = pd.read_csv(Path(raw_dir) / "gdp.csv")
    w = g[g["Country Code"] == "WLD"].set_index("Year").Value
    jp = g[g["Country Code"] == "JPN"].set_index("Year").Value
    sh = (jp / w * 100).dropna()
    end = int(sh.index.max())
    peak = int(sh.idxmax())
    facts = {
        "question": "What happened to Japan's share of the world economy?",
        "source": "World Bank, GDP in current US dollars (via datasets/gdp)",
        "source_short": "World Bank GDP (current US$)",
        "source_url": "https://data.worldbank.org/indicator/NY.GDP.MKTP.CD",
        "data_years": f"1960-{end}", "filters_short": "Japan's GDP as % of world GDP",
        "end_year": end, "peak_year": peak, "peak_pct": round(float(sh[peak]), 1), "end_pct": round(float(sh[end]), 1),
        "points": [{"year": y, "pct": round(float(sh[y]), 1)} for y in YEARS],
        "jp_peak_tn": round(float(jp[peak]) / 1e12, 2), "jp_end_tn": round(float(jp[end]) / 1e12, 2),
        "series": {"year": [int(y) for y in sh.index], "pct": [round(float(v), 2) for v in sh]},
        "review_flags": ["Exchange rates: in US dollars, a weaker yen shrinks Japan's share even when its economy grows at home"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    pd.DataFrame({"Japan GDP (US$)": jp, "World GDP (US$)": w, "Japan share (%)": sh.round(2)}).dropna().to_csv(out / "data_table.csv", index_label="Year")
    return facts
