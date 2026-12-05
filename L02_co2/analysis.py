"""
Long video L02: Who's really responsible for CO2? 175 years of emissions data.
Dataset: Our World in Data, CO2 and Greenhouse Gas Emissions (Global Carbon Project)  https://github.com/owid/co2-data
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"co2.csv": "https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv"}
START = 1850
MIN_POP = 1_000_000
PEAKERS = ["United Kingdom", "Germany", "France", "United States"]


def analyze(raw_dir, out_dir):
    d = pd.read_csv(Path(raw_dir) / "co2.csv")
    c = d[d.iso_code.notna() & ~d.iso_code.astype(str).str.startswith("OWID")]
    w = d[d.country == "World"].set_index("year")
    end = int(c.dropna(subset=["co2"]).year.max())
    r = lambda x: int(round(float(x)))
    r1 = lambda x: round(float(x), 1)
    now = c[c.year == end].dropna(subset=["co2"])
    top5 = now.sort_values("co2", ascending=False).head(5)
    pc = now[now.population >= MIN_POP].dropna(subset=["co2_per_capita"]).sort_values("co2_per_capita", ascending=False)
    rank = {n: i + 1 for i, n in enumerate(pc.country)}
    hist = now.dropna(subset=["share_global_cumulative_co2"]).sort_values("share_global_cumulative_co2", ascending=False).head(5)
    tyear = int(c.groupby("year").consumption_co2.count().loc[lambda s: s > 100].index.max())
    t = c[(c.year == tyear) & (c.population >= MIN_POP)].dropna(subset=["consumption_co2", "co2"]).set_index("country")
    tr = lambda n: {"country": n, "made": r(t.loc[n, "co2"]), "bought": r(t.loc[n, "consumption_co2"]),
                    "diff_pct": r((t.loc[n, "consumption_co2"] / t.loc[n, "co2"] - 1) * 100)}
    peaks = []
    for n in PEAKERS:
        s = c[c.country == n].set_index("year").co2.dropna()
        peaks.append({"country": n, "peak_year": int(s.idxmax()), "peak": r(s.max()), "now": r(s.loc[end]),
                      "change_pct": r((s.loc[end] / s.max() - 1) * 100)})
    cn_s, us_s = (c[c.country == n].set_index("year").co2 for n in ("China", "United States"))
    china_passed_us = int(next(y for y in range(1950, end + 1) if cn_s.get(y, 0) > us_s.get(y, 0)))
    fuels = {k: r1(w.loc[end, f"{k}_co2"] / w.loc[end, "co2"] * 100) for k in ("coal", "oil", "gas", "cement")}
    g = lambda n: d[d.country == n].set_index("year").co2_per_capita
    cn_pc, eu_pc = g("China"), g("European Union (27)")
    china_passed_eu = int(next(y for y in range(1990, end + 1) if cn_pc[y] > eu_pc[y]))
    pc_cmp = {n: r1(g(n)[end]) for n in ("China", "European Union (27)", "Germany", "United Kingdom", "France")}
    half_year = int(w[w.cumulative_co2 >= w.loc[end, "cumulative_co2"] / 2].index.min())
    pick = lambda n: now.set_index("country").loc[n]
    facts = {
        "question": "Who's really responsible for CO2?",
        "source": "Our World in Data, CO2 dataset (Global Carbon Project)",
        "source_short": "Our World in Data (Global Carbon Project)",
        "source_url": "https://github.com/owid/co2-data",
        "data_years": f"{START}-{end}", "filters_short": "fossil and industry CO2",
        "start_year": START, "end_year": end, "span_years": end - START, "trade_year": tyear,
        "world_start": r(w.loc[START, "co2"]), "world_1950": r(w.loc[1950, "co2"]), "world_2000": r(w.loc[2000, "co2"]),
        "world_end": r(w.loc[end, "co2"]), "world_bn_end": r1(w.loc[end, "co2"] / 1000),
        "growth_since_2000_pct": r((w.loc[end, "co2"] / w.loc[2000, "co2"] - 1) * 100),
        "top5": [{"country": x.country, "mt": r(x.co2), "share": r1(x.share_global_co2)} for x in top5.itertuples()],
        "top5_share": r(top5.share_global_co2.sum()),
        "pc_top": [{"country": x.country, "t": r1(x.co2_per_capita)} for x in pc.head(3).itertuples()],
        "pc": {n: {"t": r1(pick(n).co2_per_capita), "rank": rank[n]} for n in ["United States", "China", "India"]},
        "world_pc": r1(w.loc[end, "co2_per_capita"]), "n_pc": int(len(pc)),
        "hist": [{"country": x.country, "hist": r1(x.share_global_cumulative_co2), "now": r1(x.share_global_co2)}
                 for x in hist.itertuples()],
        "china_passed_us": china_passed_us, "fuels": fuels, "china_passed_eu_pc": china_passed_eu, "pc_cmp": pc_cmp,
        "hist_from": int(w.dropna(subset=["co2"]).index.min()),
        "total_bn_t": r(w.loc[end, "cumulative_co2"] / 1000), "half_since": half_year,
        "trade": [tr(n) for n in ["United Kingdom", "Germany", "United States", "China", "India"]],
        "peaks": peaks,
        "series": {"year": [int(y) for y in w.loc[START:end].index],
                   "world_bn": [r1(v / 1000) for v in w.loc[START:end, "co2"]],
                   **{n: [r1(v / 1000) if pd.notna(v) else None for v in
                          c[c.country == n].set_index("year").co2.reindex(range(START, end + 1))]
                      for n in ["China", "United States", "India", "United Kingdom"]}},
        "review_flags": [f"{end}: figures are preliminary estimates and may be revised",
                         "Borders: countries are counted by today's borders",
                         f"Trade: consumption figures run to {tyear} and are model estimates"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    tbl = c[c.year.isin([1950, 2000, end])].pivot_table(index="country", columns="year",
                                                       values=["co2", "co2_per_capita", "share_global_cumulative_co2"])
    tbl.columns = [f"{ {'co2': 'CO2 (million t)', 'co2_per_capita': 'CO2 per person (t)', 'share_global_cumulative_co2': 'Share of all CO2 since 1750 (%)'}[m]} {y}"
                   for m, y in tbl.columns]
    tbl.round(2).to_csv(out / "data_table.csv")
    return facts
