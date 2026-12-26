"""
Long video L05: Who owns the world economy? Shares of world GDP, 1960-2023.
Dataset: World Bank GDP (current US$) and population, via datasets/gdp and datasets/population on GitHub
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"gdp.csv": "https://raw.githubusercontent.com/datasets/gdp/main/data/gdp.csv",
              "pop.csv": "https://raw.githubusercontent.com/datasets/population/main/data/population.csv"}
SHOW = {"USA": "United States", "CHN": "China", "JPN": "Japan", "DEU": "Germany", "IND": "India", "GBR": "United Kingdom"}
MARKS = [1960, 1980, 1994, 2000, 2010, 2023]


def analyze(raw_dir, out_dir):
    g = pd.read_csv(Path(raw_dir) / "gdp.csv")
    p = pd.read_csv(Path(raw_dir) / "pop.csv")
    w = g[g["Country Code"] == "WLD"].set_index("Year").Value
    wp = p[p["Country Code"] == "WLD"].set_index("Year").Value
    end = int(w.index.max())
    share = {}
    for code, name in SHOW.items():
        s = (g[g["Country Code"] == code].set_index("Year").Value / w * 100).dropna()
        share[name] = s
    r1 = lambda v: round(float(v), 1)
    pp = lambda code, y: float(g[(g["Country Code"] == code) & (g.Year == y)].Value.iloc[0]) / float(
        p[(p["Country Code"] == code) & (p.Year == y)].Value.iloc[0])
    us, cn, jp, ind = share["United States"], share["China"], share["Japan"], share["India"]
    pop_share = lambda code, y: float(p[(p["Country Code"] == code) & (p.Year == y)].Value.iloc[0]) / float(wp[y]) * 100
    facts = {
        "question": "Who owns the world economy?",
        "source": "World Bank, GDP in current US dollars and population (via datasets/gdp, datasets/population)",
        "source_short": "World Bank GDP (current US$)",
        "source_url": "https://data.worldbank.org/indicator/NY.GDP.MKTP.CD",
        "data_years": f"1960-{end}", "filters_short": "share of world GDP, current US dollars",
        "end_year": end, "span_years": end - 1960,
        "world_tn": {str(y): r1(w[y] / 1e12) for y in (1960, 1980, 2000, end)},
        "world_x": round(float(w[end] / w[1960])),
        "shares": {n: {str(y): r1(s[y]) for y in MARKS if y in s.index} for n, s in share.items()},
        "us_low_year": int(us.idxmin()), "us_low": r1(us.min()),
        "cn_low_year": int(cn.idxmin()), "cn_low": r1(cn.min()), "cn_peak_year": int(cn.idxmax()), "cn_peak": r1(cn.max()),
        "jp_peak_year": int(jp.idxmax()), "jp_peak": r1(jp.max()),
        "ind_low_year": int(ind.idxmin()), "ind_low": r1(ind.min()),
        "pp_end": {n: int(round(pp(c, end), -2)) for c, n in SHOW.items()},
        "pp_world_end": int(round(float(w[end] / wp[end]), -2)),
        "pop_share_end": {"India": r1(pop_share("IND", end)), "China": r1(pop_share("CHN", end)), "United States": r1(pop_share("USA", end))},
        "series": {"year": [int(y) for y in w.index if y >= 1960]} | {n: [r1(s.get(y, float("nan"))) for y in w.index if y >= 1960] for n, s in share.items()},
        "review_flags": ["Exchange rates: shares in US dollars move with currencies; adjusted for prices (PPP), China and India are bigger",
                         f"{end}: is the latest year in this World Bank series"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2, allow_nan=True))
    pd.DataFrame({f"{n} share of world GDP (%)": s.round(2) for n, s in share.items()}).to_csv(out / "data_table.csv", index_label="Year")
    return facts
