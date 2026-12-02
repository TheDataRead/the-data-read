"""
Question: Is the world really quitting coal?
Dataset: Our World in Data, Energy dataset (electricity from Ember and the Energy Institute)
         https://github.com/owid/energy-data
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"energy.csv": "https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv"}
START = 2000


def analyze(raw_dir, out_dir):
    e = pd.read_csv(Path(raw_dir) / "energy.csv")
    w = e[e["country"] == "World"].set_index("year")
    need = ["coal_electricity", "coal_share_elec", "electricity_generation", "solar_electricity", "wind_electricity"]
    end = int(w[need].dropna().index.max())
    r1 = lambda x: round(float(x), 1)
    s, t = w.loc[START], w.loc[end]

    countries = e[e["iso_code"].notna() & ~e["iso_code"].astype(str).str.startswith("OWID")]
    a = countries[countries["year"] == START].set_index("country")["coal_electricity"]
    b = countries[countries["year"] == end].set_index("country")["coal_electricity"]
    d = (b - a).dropna().sort_values()
    up, down = d[d > 0][::-1].head(5), d[d < 0].head(5)

    series = w.loc[START:end, ["coal_electricity", "coal_share_elec", "solar_electricity", "wind_electricity"]]
    flags = []
    if end >= 2025:
        flags.append(f"World: {end} figures are preliminary estimates and may be revised")

    facts = {
        "question": "Is the world really quitting coal?",
        "source": "Our World in Data, Energy dataset (Ember; Energy Institute Statistical Review)",
        "source_short": "Our World in Data (Ember, Energy Institute)",
        "source_url": "https://github.com/owid/energy-data",
        "data_years": f"{START}-{end}",
        "filters_short": "electricity generation, world",
        "coal_share_start": r1(s["coal_share_elec"]),
        "coal_share_end": r1(t["coal_share_elec"]),
        "coal_twh_start": round(float(s["coal_electricity"])),
        "coal_twh_end": round(float(t["coal_electricity"])),
        "coal_twh_change_pct": round((t["coal_electricity"] / s["coal_electricity"] - 1) * 100),
        "total_twh_change_pct": round((t["electricity_generation"] / s["electricity_generation"] - 1) * 100),
        "solar_wind_twh_start": round(float(s["solar_electricity"] + s["wind_electricity"])),
        "solar_wind_twh_end": round(float(t["solar_electricity"] + t["wind_electricity"])),
        "solar_wind_share_end": r1(t["solar_share_elec"] + t["wind_share_elec"]),
        "biggest_increases": [{"country": c, "twh": round(float(v))} for c, v in up.items()],
        "biggest_decreases": [{"country": c, "twh": round(float(v))} for c, v in down.items()],
        "china_share_of_increase_pct": round(float(up.get("China", 0)) / float(d[d > 0].sum()) * 100),
        "series": {"year": [int(y) for y in series.index], "coal_twh": [round(float(v)) for v in series["coal_electricity"]],
                   "coal_share": [r1(v) for v in series["coal_share_elec"]],
                   "solar_wind_twh": [round(float(v)) for v in series["solar_electricity"] + series["wind_electricity"]]},
        "review_flags": flags,
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    tbl = countries[countries["year"].isin([START, end])].pivot_table(index="country", columns="year",
                                                                     values=["coal_electricity", "coal_share_elec"])
    tbl.columns = [f"{'Coal electricity (TWh)' if m == 'coal_electricity' else 'Coal share of electricity (%)'} {y}" for m, y in tbl.columns]
    tbl["Change in coal electricity (TWh)"] = tbl[f"Coal electricity (TWh) {end}"] - tbl[f"Coal electricity (TWh) {START}"]
    tbl.round(1).sort_values("Change in coal electricity (TWh)", ascending=False).to_csv(out / "data_table.csv")
    return facts
