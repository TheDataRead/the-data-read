"""
Question: Has extreme poverty really fallen? It depends on the poverty line.
Dataset: World Bank Poverty and Inequality Platform, via Our World in Data  https://github.com/owid/poverty-data
Uses the 2017-PPP series (lines in 2017 international dollars per person per day).
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"pip.csv": "https://raw.githubusercontent.com/owid/poverty-data/main/datasets/pip_dataset.csv"}
LINES = {"$2.15": "headcount_ratio_international_povline", "$10": "headcount_ratio_1000", "$30": "headcount_ratio_3000"}
POP_COL = {"$2.15": "headcount_international_povline", "$10": "headcount_1000", "$30": "headcount_3000"}


def analyze(raw_dir, out_dir):
    d = pd.read_csv(Path(raw_dir) / "pip.csv")
    w = d[(d.country == "World") & (d.ppp_version == 2017)].set_index("year").sort_index()
    w = w.dropna(subset=list(LINES.values()))
    start, end = int(w.index.min()), int(w.index.max())
    s, t = w.loc[start], w.loc[end]
    lines = []
    for k, col in LINES.items():
        row = {"line": k, "start": round(float(s[col])), "end": round(float(t[col])),
               "change": round(float(t[col] - s[col]))}
        pc = POP_COL[k]
        if pc in w.columns and pd.notna(s.get(pc)) and pd.notna(t.get(pc)):
            row["people_start_bn"] = round(float(s[pc]) / 1e9, 1)
            row["people_end_bn"] = round(float(t[pc]) / 1e9, 1)
        lines.append(row)
    facts = {
        "question": "Has extreme poverty really fallen?",
        "source": "World Bank Poverty and Inequality Platform (via Our World in Data), 2017 PPP",
        "source_short": "World Bank PIP (via Our World in Data)",
        "source_url": "https://github.com/owid/poverty-data",
        "data_years": f"{start}-{end}",
        "filters_short": "world, income or spending per person per day",
        "start_year": start, "end_year": end,
        "lines": lines,
        "series": {"year": [int(y) for y in w.index],
                   **{k: [round(float(v), 1) for v in w[col]] for k, col in LINES.items()}},
        "review_flags": [f"{end}: this series ends in {end} and uses 2017 prices; the World Bank has since updated its lines"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    tbl = w[list(LINES.values())].rename(columns={v: f"Share below {k}/day (%)" for k, v in LINES.items()}).round(1)
    tbl.to_csv(out / "data_table.csv", index_label="Year")
    return facts
