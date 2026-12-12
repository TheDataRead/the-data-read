"""
Long video L03: 70 years of life expectancy (1950-2019): the gains, the dips and the gaps.
Dataset: Our World in Data, life expectancy (Riley 2005; Clio Infra 2015; UN World Population Prospects 2019)
         https://github.com/owid/owid-datasets
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"life.csv": "https://raw.githubusercontent.com/owid/owid-datasets/master/datasets/Life%20expectancy%20-%20Riley%20%282005%29%2C%20Clio%20Infra%20%282015%29%2C%20and%20UN%20%282019%29/Life%20expectancy%20-%20Riley%20%282005%29%2C%20Clio%20Infra%20%282015%29%2C%20and%20UN%20%282019%29.csv"}
START = 1950
REGIONS = ["Africa", "Americas", "Asia", "Europe", "Oceania"]
# territories and micro-states left out of the top/bottom comparisons
SMALL = {"Monaco", "San Marino", "Cayman Islands", "Macao", "Andorra", "Liechtenstein", "Bermuda", "Guernsey", "Jersey",
         "Faeroe Islands", "Gibraltar", "Greenland", "Isle of Man", "Falkland Islands", "Saint Helena", "Montserrat",
         "Anguilla", "Tokelau", "Niue", "Nauru", "Tuvalu", "Wallis and Futuna", "Saint Pierre and Miquelon",
         "Cook Islands", "Marshall Islands", "Palau", "Kiribati", "American Samoa", "Northern Mariana Islands",
         "British Virgin Islands", "Turks and Caicos Islands", "Sint Maarten (Dutch part)",
         "Bonaire Sint Eustatius and Saba", "Curacao", "Aruba", "Saint Kitts and Nevis", "Dominica", "Seychelles"}
DIPS = {"Cambodia": (1960, 1985), "Rwanda": (1975, 2000), "Zimbabwe": (1975, 2019), "Botswana": (1975, 2019),
        "Eswatini": (1975, 2019)}


def analyze(raw_dir, out_dir):
    l = pd.read_csv(Path(raw_dir) / "life.csv")
    end = int(l.Year.max())
    L = lambda n: l[l.Entity == n].set_index("Year")["Life expectancy"]
    r1 = lambda x: round(float(x), 1)
    w = L("World")
    countries = l[~l.Entity.isin(SMALL | set(REGIONS) | {"World", "Latin America and the Caribbean", "Northern America"})]
    a = countries[countries.Year == START].set_index("Entity")["Life expectancy"]
    b = countries[countries.Year == end].set_index("Entity")["Life expectancy"]
    gain = (b - a).dropna().sort_values(ascending=False)
    pick = lambda n: {"start": r1(a[n]), "end": r1(b[n]), "gain": r1(b[n] - a[n])}
    dips = {}
    for n, (y0, y1) in DIPS.items():
        s = L(n).loc[y0:y1]
        low_y = int(s.idxmin())
        pre = s.loc[:low_y]
        peak_y = int(pre.idxmax())
        dips[n] = {"peak_year": peak_y, "peak": r1(s[peak_y]), "low_year": low_y, "low": r1(s[low_y]),
                   "drop": r1(s[peak_y] - s[low_y]), "end": r1(L(n)[end])}
    gap = lambda s: {"top": s.idxmax(), "top_le": r1(s.max()), "bottom": s.idxmin(), "bottom_le": r1(s.min()),
                     "gap": r1(s.max() - s.min())}
    facts = {
        "question": "How has life expectancy changed since 1950?",
        "source": "Our World in Data: Riley (2005), Clio Infra (2015), UN World Population Prospects (2019)",
        "source_short": "Our World in Data (UN WPP 2019)",
        "source_url": "https://ourworldindata.org/life-expectancy",
        "data_years": f"{START}-{end}", "filters_short": "life expectancy at birth",
        "start_year": START, "end_year": end, "span_years": end - START,
        "world_start": r1(w[START]), "world_end": r1(w[end]), "world_gain": r1(w[end] - w[START]),
        "world_1980": r1(w[1980]), "world_2000": r1(w[2000]),
        "us_1950": r1(L("United States")[START]),
        "top_gain": [{"country": n, **pick(n)} for n in gain.head(5).index],
        "big": {n: pick(n) for n in ["China", "India", "Bangladesh", "Ethiopia", "United States"]},
        "regions": {r: {"start": r1(L(r)[START]), "end": r1(L(r)[end])} for r in REGIONS},
        "dips": dips,
        "gap_start": gap(a.dropna()), "gap_end": gap(b.dropna()),
        "top_end": [{"country": n, "le": r1(v)} for n, v in b.sort_values(ascending=False).head(4).items()],
        "bottom_end": [{"country": n, "le": r1(v)} for n, v in b.sort_values().head(4).items()],
        "series": {"year": [int(y) for y in w.loc[START:end].index], "World": [r1(v) for v in w.loc[START:end]],
                   **{r: [r1(v) for v in L(r).loc[START:end]] for r in REGIONS},
                   **{n: [r1(v) for v in L(n).loc[START:end]] for n in DIPS}},
        "review_flags": [f"{end}: the series ends before COVID-19, which lowered life expectancy in many countries",
                         "Estimates: figures for early decades and for countries in crisis are modelled estimates"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    t = l[l.Year.isin([1950, 1970, 1990, 2000, end])].pivot_table(index="Entity", columns="Year", values="Life expectancy")
    t.columns = [f"Life expectancy {y}" for y in t.columns]
    t.round(1).to_csv(out / "data_table.csv", index_label="Country or region")
    return facts
