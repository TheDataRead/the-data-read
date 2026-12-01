"""
Question: How much warmer is now than the decade you were born?
Dataset: NASA GISTEMP global temperature anomalies (vs 1951-1980), via datasets/global-temp on GitHub
         https://github.com/datasets/global-temp
"""
import json
from pathlib import Path

import pandas as pd

DATA_FILES = {"temp.csv": "https://raw.githubusercontent.com/datasets/global-temp/main/data/annual.csv"}
FIRST_DECADE = 1950


def analyze(raw_dir, out_dir):
    t = pd.read_csv(Path(raw_dir) / "temp.csv")
    g = t[t.Source == "GISTEMP"].set_index("Year")["Mean"].sort_index()
    counts = g.groupby(g.index // 10 * 10).size()
    full = [int(d) for d, n in counts.items() if n == 10]
    last_full = max(full)
    recent_start = last_full + 10
    recent = g[g.index >= recent_start]
    dec = g.groupby(g.index // 10 * 10).mean()
    decades = [d for d in dec.index if d >= FIRST_DECADE]
    rec = round(float(recent.mean()), 2)
    rows = [{"decade": f"{int(d)}s", "anomaly": round(float(dec[d]), 2), "warmer_now": round(rec - float(dec[d]), 1)}
            for d in decades if d < recent_start]
    hottest = int(g.idxmax())
    means = [float(dec[d]) for d in decades]  # includes the partial recent decade last
    streak = 0
    for a, b in zip(means[::-1][1:], means[::-1][:-1]):
        if b > a:
            streak += 1
        else:
            break
    facts = {
        "question": "How much warmer is now than the decade you were born?",
        "source": "NASA GISTEMP v4 global surface temperature (via datasets/global-temp)",
        "source_short": "NASA GISTEMP (global average)",
        "source_url": "https://github.com/datasets/global-temp",
        "data_years": f"{FIRST_DECADE}-{int(g.index.max())}",
        "filters_short": "vs 1951-1980 average",
        "recent_label": f"{recent_start}-{int(recent.index.max())}",
        "recent_years": int(len(recent)),
        "recent_anomaly": rec,
        "decades": rows,
        "decades_warmer_in_a_row": streak,
        "streak_since": f"{int(decades[-1 - streak])}s",
        "hottest_year": hottest, "hottest_anomaly": round(float(g.max()), 2),
        "series": {"year": [int(y) for y in g.index if y >= FIRST_DECADE],
                   "anomaly": [round(float(v), 2) for y, v in g.items() if y >= FIRST_DECADE]},
        "review_flags": [f"{recent_start}s: only {len(recent)} years in, so that average can still change"],
    }
    out = Path(out_dir)
    (out / "facts.json").write_text(json.dumps(facts, indent=2))
    pd.DataFrame(rows + [{"decade": facts["recent_label"], "anomaly": rec, "warmer_now": 0.0}]) \
        .rename(columns={"decade": "Decade", "anomaly": "Average vs 1951-1980 (°C)",
                         "warmer_now": f"How much warmer {facts['recent_label']} is (°C)"}) \
        .to_csv(out / "data_table.csv", index=False)
    return facts
