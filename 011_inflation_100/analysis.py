"""
Question: What does $100 from your birth year buy today?
Dataset: US Bureau of Labor Statistics CPI-U (via datasets/cpi-us on GitHub)  https://github.com/datasets/cpi-us
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"cpi.csv": "https://raw.githubusercontent.com/datasets/cpi-us/main/data/cpiai.csv"}
YEARS = [1960, 1970, 1980, 1990, 2000, 2010, 2020]


def analyze(raw_dir, out_dir):
    c = pd.read_csv(Path(raw_dir) / "cpi.csv", parse_dates=["Date"])
    c["year"] = c.Date.dt.year
    annual = c.groupby("year").Index.mean()
    last = c.iloc[-1]
    now = float(last.Index)
    month = last.Date.strftime("%B %Y")
    rows = [{"year": y, "need": int(round(100 * now / annual[y])), "worth": int(round(100 * annual[y] / now))} for y in YEARS]
    facts = {
        "question": "What does $100 from your birth year buy today?",
        "source": "US Bureau of Labor Statistics, CPI-U (via datasets/cpi-us)",
        "source_short": "US BLS consumer price index (CPI-U)",
        "source_url": "https://www.bls.gov/cpi/",
        "data_years": f"1913-{last.Date.year}", "filters_short": "US prices, all items",
        "base": 100, "latest_month": month, "latest_year": int(last.Date.year),
        "rows": rows,
        "need_1913": int(round(100 * now / annual[1913])),
        "review_flags": [f"{month}: is the latest month; averages hide that some prices rose far more than others"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    pd.DataFrame({"Year": annual.index, "Average CPI": annual.round(2).values,
                  f"$100 then in {month} dollars": (100 * now / annual).round(0).values}).to_csv(out / "data_table.csv", index=False)
    return facts
