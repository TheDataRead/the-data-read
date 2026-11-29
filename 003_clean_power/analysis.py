"""
Question: Who switched to clean electricity fastest?
Dataset: Our World in Data, Energy dataset (Ember; Energy Institute)  https://github.com/owid/energy-data
"Clean" = low-carbon electricity: solar, wind, hydro, nuclear, bioenergy and other renewables.
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"energy.csv": "https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv"}
START = 2015
MIN_TWH = 20  # countries making at least this much electricity in the latest year


def analyze(raw_dir, out_dir):
    e = pd.read_csv(Path(raw_dir) / "energy.csv")
    c = e[e["iso_code"].notna() & ~e["iso_code"].astype(str).str.startswith("OWID")]
    end = int(c.dropna(subset=["low_carbon_share_elec"])["year"].max())
    a = c[c.year == START].set_index("country")
    b = c[c.year == end].set_index("country")
    df = pd.DataFrame({"start": a["low_carbon_share_elec"], "end": b["low_carbon_share_elec"],
                       "twh": b["electricity_generation"],
                       "sw_start": a["solar_share_elec"] + a["wind_share_elec"],
                       "sw_end": b["solar_share_elec"] + b["wind_share_elec"],
                       "nuc_gain": b["nuclear_share_elec"] - a["nuclear_share_elec"],
                       "hydro_gain": b["hydro_share_elec"] - a["hydro_share_elec"]}).dropna()
    df = df[df["twh"] >= MIN_TWH]
    df["gain"] = df["end"] - df["start"]
    df["sw_gain"] = df["sw_end"] - df["sw_start"]
    top = df.sort_values("gain", ascending=False).head(5)
    w = e[e.country == "World"].set_index("year")
    # countries already near 100% clean in START (could not climb much)
    already = df[df["start"] >= 90].sort_values("start", ascending=False)
    lead = top.iloc[0]
    flags = ["Hydro: output swings with rainfall, so one wet or dry year can move a country"]
    if end >= 2025:
        flags.append(f"{end}: figures are preliminary estimates and may be revised")
    facts = {
        "question": "Who switched to clean electricity fastest?",
        "source": "Our World in Data, Energy dataset (Ember; Energy Institute Statistical Review)",
        "source_short": "Our World in Data (Ember, Energy Institute)",
        "source_url": "https://github.com/owid/energy-data",
        "data_years": f"{START}-{end}",
        "filters_short": f"countries making {MIN_TWH}+ TWh",
        "start_year": START, "end_year": end, "n_countries": int(len(df)),
        "top": [{"country": n, "start": round(r.start), "end": round(r.end), "gain": round(r.gain),
                 "sw_gain": round(r.sw_gain), "nuclear_gain": round(r.nuc_gain), "hydro_gain": round(r.hydro_gain)} for n, r in top.iterrows()],
        "lead_country": top.index[0], "lead_gain": round(lead.gain),
        "lead_sw_share_of_gain_pct": round(lead.sw_gain / lead.gain * 100),
        "world_start": round(float(w.loc[START, "low_carbon_share_elec"])),
        "world_end": round(float(w.loc[end, "low_carbon_share_elec"])),
        "n_already_90": int(len(already)),
        "already_examples": list(already.index[:3]),
        "review_flags": flags,
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    df.rename(columns={"start": f"Clean share {START} (%)", "end": f"Clean share {end} (%)",
                       "twh": f"Electricity {end} (TWh)", "gain": "Change (points)",
                       "sw_start": f"Solar+wind share {START} (%)", "sw_end": f"Solar+wind share {end} (%)",
                       "sw_gain": "Solar+wind change (points)",
                       "nuc_gain": "Nuclear change (points)", "hydro_gain": "Hydro change (points)"}).round(1) \
        .sort_values("Change (points)", ascending=False).to_csv(out / "data_table.csv", index_label="Country")
    return facts
