"""
Question: In which countries do people trust each other most?
Dataset: World Values Survey (wave 6, 2010-2014), via Our World in Data  https://github.com/owid/owid-datasets
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"trust_wvs.csv": "https://raw.githubusercontent.com/owid/owid-datasets/master/datasets/Trust%20%E2%80%93%20World%20Value%20Survey/Trust%20%E2%80%93%20World%20Value%20Survey.csv"}
WAVE = 2014


def analyze(raw_dir, out_dir):
    t = pd.read_csv(Path(raw_dir) / "trust_wvs.csv")
    t.columns = ["c", "y", "v"]
    z = t[t.y == WAVE].sort_values("v", ascending=False)
    r1 = lambda v: round(float(v), 1)
    pick = {n: r1(z[z.c == n].v.iloc[0]) for n in ["United States", "Germany", "India", "Japan"]}
    facts = {
        "question": "In which countries do people trust each other most?",
        "source": "World Values Survey, wave 6 (2010-2014), via Our World in Data",
        "source_short": "World Values Survey (via Our World in Data)",
        "source_url": "https://www.worldvaluessurvey.org/",
        "data_years": "2010-2014", "filters_short": "'most people can be trusted'",
        "wave": WAVE, "wave_start": 2010, "n_countries": int(len(z)),
        "top": [{"country": r.c, "pct": r1(r.v)} for r in z.head(5).itertuples()],
        "bottom": [{"country": r.c, "pct": r1(r.v)} for r in z.tail(3).iloc[::-1].itertuples()],
        "big": pick, "gap_x": round(float(z.v.iloc[0] / z.v.iloc[-1])),
        "review_flags": ["Survey: wave 6 ran from 2010 to 2014, so these answers are over a decade old"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    z[["c", "v"]].rename(columns={"c": "Country", "v": "Say most people can be trusted (%)"}).round(1).to_csv(out / "data_table.csv", index=False)
    return facts
