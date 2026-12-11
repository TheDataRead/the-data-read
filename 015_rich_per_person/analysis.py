"""
Question: Which countries are richest per person?
Dataset: World Bank GDP (current US$) and population, via datasets/gdp and datasets/population on GitHub
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"gdp.csv": "https://raw.githubusercontent.com/datasets/gdp/main/data/gdp.csv",
              "pop.csv": "https://raw.githubusercontent.com/datasets/population/main/data/population.csv"}
AGG = set("""AFE AFW ARB CEB CSS EAP EAR EAS ECA ECS EMU EUU FCS HIC HPC IBD IBT IDA IDB IDX INX LAC LCN LDC LIC LMC LMY
LTE MEA MIC MNA NAC OED OSS PRE PSS PST SAS SSA SSF SST TEA TEC TLA TMN TSA TSS UMC WLD""".split())
MIN_POP = 1_000_000


def analyze(raw_dir, out_dir):
    g = pd.read_csv(Path(raw_dir) / "gdp.csv")
    p = pd.read_csv(Path(raw_dir) / "pop.csv")
    end = int(g.Year.max())
    w_pc = float(g[(g["Country Code"] == "WLD") & (g.Year == end)].Value.iloc[0] /
                 p[(p["Country Code"] == "WLD") & (p.Year == end)].Value.iloc[0])
    m = g[(g.Year == end) & ~g["Country Code"].isin(AGG)].merge(p[p.Year == end], on=["Country Code", "Year"],
                                                                 suffixes=("_g", "_p"))
    m = m[m.Value_p >= MIN_POP].copy()
    m["pc"] = m.Value_g / m.Value_p
    m = m.sort_values("pc", ascending=False).reset_index(drop=True)
    rank = {c: i + 1 for i, c in enumerate(m["Country Code"])}
    pc = lambda c: int(round(float(m.loc[m["Country Code"] == c, "pc"].iloc[0])))
    facts = {
        "question": "Which countries are richest per person?",
        "source": "World Bank GDP and population (via datasets/gdp and datasets/population)",
        "source_short": "World Bank GDP and population",
        "source_url": "https://data.worldbank.org/indicator/NY.GDP.PCAP.CD",
        "data_years": str(end), "filters_short": "GDP per person, US dollars, countries over 1 million people",
        "end_year": end, "n": int(len(m)), "world_pc": int(round(w_pc)),
        "top": [{"country": r["Country Name_g"], "usd": int(round(r.pc))} for _, r in m.head(5).iterrows()],
        "big": {n: {"usd": pc(c), "rank": rank[c]} for n, c in
                [("United States", "USA"), ("Germany", "DEU"), ("Japan", "JPN"), ("China", "CHN"), ("India", "IND")]},
        "review_flags": ["Ireland: its GDP is boosted by profits that multinational companies book there"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    m[["Country Name_g", "pc", "Value_g", "Value_p"]].rename(columns={
        "Country Name_g": "Country", "pc": f"GDP per person {end} (US$)", "Value_g": f"GDP {end} (US$)",
        "Value_p": f"Population {end}"}).round(0).to_csv(out / "data_table.csv", index=False)
    return facts
