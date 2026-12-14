"""
Question: How has the list of the world's biggest countries changed since 1960?
Dataset: World Bank population estimates, via datasets/population on GitHub  https://github.com/datasets/population
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"pop.csv": "https://raw.githubusercontent.com/datasets/population/main/data/population.csv"}
AGG = set("""AFE AFW ARB CEB CSS EAP EAR EAS ECA ECS EMU EUU FCS HIC HPC IBD IBT IDA IDB IDX INX LAC LCN LDC LIC LMC LMY
LTE MEA MIC MNA NAC OED OSS PRE PSS PST SAS SSA SSF SST TEA TEC TLA TMN TSA TSS UMC WLD""".split())
START = 1960
NAMES = {"Russian Federation": "Russia"}


def analyze(raw_dir, out_dir):
    p = pd.read_csv(Path(raw_dir) / "pop.csv")
    p = p[~p["Country Code"].isin(AGG)]
    end = int(p.Year.max())
    top = lambda y: p[p.Year == y].sort_values("Value", ascending=False).head(10)
    t0, t1 = top(START), top(end)
    nm = lambda n: NAMES.get(n, n)
    ind = p[p["Country Code"] == "IND"].set_index("Year").Value
    chn = p[p["Country Code"] == "CHN"].set_index("Year").Value
    new = [nm(n) for n in t1["Country Name"] if n not in set(t0["Country Name"])]
    gone = [nm(n) for n in t0["Country Name"] if n not in set(t1["Country Name"])]
    facts = {
        "question": "How has the list of the world's biggest countries changed?",
        "source": "World Bank population estimates (via datasets/population)",
        "source_short": "World Bank population estimates",
        "source_url": "https://github.com/datasets/population",
        "data_years": f"{START}-{end}", "filters_short": "total population",
        "start_year": START, "end_year": end, "top_n": 10,
        "top_start": [{"country": nm(r["Country Name"]), "m": int(round(r.Value / 1e6))} for _, r in t0.iterrows()],
        "top_end": [{"country": nm(r["Country Name"]), "m": int(round(r.Value / 1e6))} for _, r in t1.iterrows()],
        "india_passed_china": int(next(y for y in ind.index if ind[y] > chn[y])),
        "new_in_top10": new, "dropped_out": gone, "n_new": len(new),
        "review_flags": ["Estimates: population figures between censuses are estimates, so the exact year India passed China is uncertain"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    t = p[p.Year.isin([START, end])].pivot_table(index="Country Name", columns="Year", values="Value")
    t.columns = [f"Population {y}" for y in t.columns]
    t.sort_values(t.columns[-1], ascending=False).to_csv(out / "data_table.csv")
    return facts
