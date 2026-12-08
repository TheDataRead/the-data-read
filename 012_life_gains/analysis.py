"""
Question: Which countries added the most years of life since 1950?
Dataset: Our World in Data, life expectancy (Riley 2005; Clio Infra 2015; UN World Population Prospects 2019)
         https://github.com/owid/owid-datasets
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"life.csv": "https://raw.githubusercontent.com/owid/owid-datasets/master/datasets/Life%20expectancy%20-%20Riley%20%282005%29%2C%20Clio%20Infra%20%282015%29%2C%20and%20UN%20%282019%29/Life%20expectancy%20-%20Riley%20%282005%29%2C%20Clio%20Infra%20%282015%29%2C%20and%20UN%20%282019%29.csv"}
START = 1950
NOT_COUNTRIES = {"World", "Africa", "Americas", "Asia", "Europe", "Oceania", "Latin America and the Caribbean",
                 "Northern America"}
MIN_POP_NOTE = "countries and territories with data in both years"


def analyze(raw_dir, out_dir):
    l = pd.read_csv(Path(raw_dir) / "life.csv")
    l = l[~l.Entity.isin(NOT_COUNTRIES - {"World"})]
    end = int(l.Year.max())
    a = l[l.Year == START].set_index("Entity")["Life expectancy"]
    b = l[l.Year == end].set_index("Entity")["Life expectancy"]
    gain = (b - a).dropna().drop("World", errors="ignore").sort_values(ascending=False)
    top = gain.head(5)
    pick = lambda n: {"start": round(float(a[n]), 1), "end": round(float(b[n]), 1), "gain": round(float(b[n] - a[n]), 1)}
    facts = {
        "question": "Which countries added the most years of life since 1950?",
        "source": "Our World in Data: Riley (2005), Clio Infra (2015), UN World Population Prospects (2019)",
        "source_short": "Our World in Data (UN WPP 2019)",
        "source_url": "https://ourworldindata.org/life-expectancy",
        "data_years": f"{START}-{end}", "filters_short": "life expectancy at birth",
        "start_year": START, "end_year": end, "n": int(len(gain)),
        "world": pick("World"),
        "top": [{"country": n, **pick(n)} for n in top.index],
        "big": {n: pick(n) for n in ["China", "India", "United States", "Nigeria"]},
        "review_flags": [f"{end}: the series ends before COVID-19, which lowered life expectancy in many countries"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    pd.DataFrame({f"Life expectancy {START}": a, f"Life expectancy {end}": b, "Years gained": b - a}).dropna()         .round(1).sort_values("Years gained", ascending=False).to_csv(out / "data_table.csv", index_label="Country")
    return facts
