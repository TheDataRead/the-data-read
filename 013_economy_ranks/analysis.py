"""
Question: Who climbed the ranks of the world's biggest economies, 2000 to 2023?
Dataset: World Bank GDP (current US$), via datasets/gdp on GitHub  https://github.com/datasets/gdp
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"gdp.csv": "https://raw.githubusercontent.com/datasets/gdp/main/data/gdp.csv"}
AGG = set("""AFE AFW ARB CEB CSS EAP EAR EAS ECA ECS EMU EUU FCS HIC HPC IBD IBT IDA IDB IDX INX LAC LCN LDC LIC LMC LMY
LTE MEA MIC MNA NAC OED OSS PRE PSS PST SAS SSA SSF SST TEA TEC TLA TMN TSA TSS UMC WLD""".split())
START = 2000
WATCH = ["China", "India", "Indonesia", "Russian Federation", "Brazil", "Japan", "Italy"]
NAMES = {"Russian Federation": "Russia"}


def analyze(raw_dir, out_dir):
    g = pd.read_csv(Path(raw_dir) / "gdp.csv")
    g = g[~g["Country Code"].isin(AGG)]
    end = int(g.Year.max())
    rank = lambda y: g[g.Year == y].sort_values("Value", ascending=False).reset_index(drop=True)
    r0, r1 = rank(START), rank(end)
    pos = lambda r, n: int(r.index[r["Country Name"] == n][0]) + 1
    val = lambda r, n: round(float(r.loc[r["Country Name"] == n, "Value"].iloc[0]) / 1e12, 2)
    nm = lambda n: NAMES.get(n, n)
    facts = {
        "question": "Who climbed the ranks of the world's biggest economies?",
        "source": "World Bank, GDP in current US dollars (via datasets/gdp)",
        "source_short": "World Bank GDP (current US$)",
        "source_url": "https://data.worldbank.org/indicator/NY.GDP.MKTP.CD",
        "data_years": f"{START}-{end}", "filters_short": "GDP, current US dollars",
        "start_year": START, "end_year": end,
        "top_start": [{"country": nm(n), "tn": val(r0, n)} for n in r0["Country Name"].head(10)],
        "top_end": [{"country": nm(n), "tn": val(r1, n)} for n in r1["Country Name"].head(10)],
        "moves": [{"country": nm(n), "rank_start": pos(r0, n), "rank_end": pos(r1, n)} for n in WATCH],
        "us_start": val(r0, "United States"), "us_end": val(r1, "United States"),
        "china_start": val(r0, "China"), "china_end": val(r1, "China"),
        "india_start": val(r0, "India"), "india_end": val(r1, "India"),
        "review_flags": ["Exchange rates: GDP in US dollars moves with exchange rates and isn't adjusted for inflation"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    t = g[g.Year.isin([START, end])].pivot_table(index="Country Name", columns="Year", values="Value") / 1e9
    t.columns = [f"GDP {y} (billion US$)" for y in t.columns]
    t.round(1).sort_values(t.columns[-1], ascending=False).to_csv(out / "data_table.csv")
    return facts
