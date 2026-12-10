"""
Question: Which countries' populations grew fastest since 2000?
Dataset: World Bank population estimates, via datasets/population on GitHub  https://github.com/datasets/population
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"pop.csv": "https://raw.githubusercontent.com/datasets/population/main/data/population.csv"}
AGG = set("""AFE AFW ARB CEB CSS EAP EAR EAS ECA ECS EMU EUU FCS HIC HPC IBD IBT IDA IDB IDX INX LAC LCN LDC LIC LMC LMY
LTE MEA MIC MNA NAC OED OSS PRE PSS PST SAS SSA SSF SST TEA TEC TLA TMN TSA TSS UMC WLD""".split())
START = 2000
MIN_POP = 5_000_000
NAMES = {"Congo, Dem. Rep.": "DR Congo"}


def analyze(raw_dir, out_dir):
    p = pd.read_csv(Path(raw_dir) / "pop.csv")
    w = p[p["Country Code"] == "WLD"].set_index("Year").Value
    p = p[~p["Country Code"].isin(AGG)]
    end = int(p.Year.max())
    a = p[p.Year == START].set_index("Country Name").Value
    b = p[p.Year == end].set_index("Country Name").Value
    gr = ((b / a - 1) * 100).dropna()
    gr = gr[b.reindex(gr.index) >= MIN_POP].sort_values(ascending=False)
    top = gr.head(6)
    nm = lambda n: NAMES.get(n, n)
    pick = lambda n: {"start_m": round(float(a[n]) / 1e6, 1), "end_m": round(float(b[n]) / 1e6, 1), "pct": round(float(gr[n]))}
    facts = {
        "question": "Which countries' populations grew fastest since 2000?",
        "source": "World Bank population estimates (via datasets/population)",
        "source_short": "World Bank population estimates",
        "source_url": "https://github.com/datasets/population",
        "data_years": f"{START}-{end}", "filters_short": "countries over 5 million people",
        "start_year": START, "end_year": end,
        "world_pct": round(float((w[end] / w[START] - 1) * 100)),
        "top": [{"country": nm(n), **pick(n)} for n in top.index],
        "top_n_checked": 10,
        "africa_in_top10": int(sum(1 for n in gr.head(10).index if n in {"Chad", "Niger", "Angola", "Congo, Dem. Rep.",
                                   "Burundi", "Uganda", "Mali", "Tanzania", "Zambia", "Burkina Faso", "Somalia",
                                   "Senegal", "Benin", "Cameroon", "Madagascar", "Mozambique", "Malawi", "Guinea",
                                   "South Sudan", "Ethiopia", "Nigeria", "Kenya", "Rwanda", "Sudan"})),
        "big": {nm(n): pick(n) for n in ["Nigeria", "India", "China", "United States"]},
        "review_flags": ["Migrants: in Gulf states, much of the growth is foreign workers, not births"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    pd.DataFrame({f"Population {START}": a, f"Population {end}": b, "Growth (%)": (b / a - 1) * 100}).dropna()         .round(1).sort_values("Growth (%)", ascending=False).to_csv(out / "data_table.csv", index_label="Country")
    return facts
