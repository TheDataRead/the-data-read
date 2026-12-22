"""
Question: How many Americans live alone, and how has that changed since 1900?
Dataset: IPUMS census samples and US Census Bureau, via Our World in Data  https://github.com/owid/owid-datasets
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {
    "alone_age.csv": "https://raw.githubusercontent.com/owid/owid-datasets/master/datasets/Percentage%20of%20Americans%20living%20alone%2C%20by%20age%20-%20IPUMS/Percentage%20of%20Americans%20living%20alone%2C%20by%20age%20-%20IPUMS.csv",
    "alone_uscan.csv": "https://raw.githubusercontent.com/owid/owid-datasets/master/datasets/Percentage%20of%20adults%20living%20alone%20in%20the%20US%20and%20Canada-%20US%20Census%20Bureau%20%26%20Statistics%20Canada/Percentage%20of%20adults%20living%20alone%20in%20the%20US%20and%20Canada-%20US%20Census%20Bureau%20%26%20Statistics%20Canada.csv",
}
AGES = [30, 60, 75, 89]


def analyze(raw_dir, out_dir):
    a = pd.read_csv(Path(raw_dir) / "alone_age.csv")
    tot = [c for c in a.columns if "by age, total" in c][0]
    a = a[a.Entity.str.startswith("Age ")].dropna(subset=[tot])
    a["age"] = a.Entity.str.slice(4).astype(int)
    p = a.pivot_table(index="age", columns="Year", values=tot)
    y0, y1 = int(p.columns.min()), int(p.columns.max())
    u = pd.read_csv(Path(raw_dir) / "alone_uscan.csv")
    u.columns = ["c", "y", "v"]
    us = u[u.c == "United States"].set_index("y").v
    ages = {str(g): {"start": round(float(p.loc[g, y0]), 1), "end": round(float(p.loc[g, y1]), 1),
                     "peak": round(float(p.loc[g].max()), 1), "peak_year": int(p.loc[g].idxmax())} for g in AGES}
    facts = {
        "question": "How many Americans live alone?",
        "source": "IPUMS USA census samples (Ruggles et al.) and US Census Bureau, via Our World in Data",
        "source_short": "IPUMS / US Census Bureau (via Our World in Data)",
        "source_url": "https://github.com/owid/owid-datasets",
        "data_years": f"{y0}-{y1}", "filters_short": "US adults living in one-person homes",
        "start_year": y0, "end_year": y1, "age_list": AGES, "ages": ages,
        "us_first_year": int(us.index.min()), "us_first": round(float(us.iloc[0]), 1),
        "us_last_year": int(us.index.max()), "us_last": round(float(us.iloc[-1]), 1),
        "series": {str(g): [round(float(p.loc[g, y]), 1) for y in p.columns] for g in AGES} | {"year": [int(y) for y in p.columns]},
        "review_flags": [f"Living alone: is not the same as being lonely; these figures end in {y1}"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    p.round(2).add_prefix("Living alone % in ").to_csv(out / "data_table.csv", index_label="Age")
    return facts
