"""
Question: Do Americans trust each other less than they used to?
Dataset: General Social Survey (NORC), via Our World in Data  https://github.com/owid/owid-datasets
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"trust_gss.csv": "https://raw.githubusercontent.com/owid/owid-datasets/master/datasets/Interpersonal%20Trust%20-%20General%20Social%20Survey%20%28GSS%29/Interpersonal%20Trust%20-%20General%20Social%20Survey%20%28GSS%29.csv"}


def analyze(raw_dir, out_dir):
    t = pd.read_csv(Path(raw_dir) / "trust_gss.csv")
    s = t.set_index("Year").iloc[:, -1].dropna()
    first, last = int(s.index.min()), int(s.index.max())
    peak = int(s.idxmax())
    low = int(s.idxmin())
    facts = {
        "question": "Do Americans trust each other less than they used to?",
        "source": "General Social Survey (NORC at the University of Chicago), via Our World in Data",
        "source_short": "General Social Survey (via Our World in Data)",
        "source_url": "https://gss.norc.org/",
        "data_years": f"{first}-{last}", "filters_short": "US adults: 'most people can be trusted'",
        "first_year": first, "last_year": last, "span_years": last - first,
        "first_pct": round(float(s[first])), "last_pct": round(float(s[last])),
        "peak_year": peak, "peak_pct": round(float(s[peak])), "low_year": low, "low_pct": round(float(s[low]), 1),
        "drop_pts": round(float(s[first] - s[last])),
        "never_above_40_since": int(min(y for y in s.index if all(s[x] < 40 for x in s.index if x >= y))),
        "series": {"year": [int(y) for y in s.index], "pct": [round(float(v), 1) for v in s]},
        "review_flags": [f"Survey: these figures end in {last}; the GSS has run since, so newer years may differ"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    s.rename("Say most people can be trusted (%)").to_csv(out / "data_table.csv", index_label="Year")
    return facts
