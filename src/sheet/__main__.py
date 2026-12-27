"""python -m sheet : writes reports/, assets/plans.png and web/data.json"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import yaml

from .model import Luck, new_orders, run

ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    c = yaml.safe_load((ROOT / "config.yml").read_text())
    t = {p: run(c, p) for p in c["plans"]}
    for p, r in t.items():
        print(f"{c['plans'][p]['name']:32}", {k: round(v, 1) for k, v in r.items()})
    busy = {n: {p: round(run({**c, "orders": n}, p, days=2000)["waste"], 1) for p in ("daily", "due", "keep", "both")} for n in (0.5, 1.1, 2, 4)}
    rack = {n: round(run({**c, "shelf": n}, "both", days=3000)["waste"], 1) for n in (1, 2, 4, 8)}
    print("waste by orders a day", busy, "\nwaste by places on the rack", rack)
    (ROOT / "reports/results.json").write_text(json.dumps({"plans": t, "waste_by_orders": busy, "waste_by_rack": rack}, indent=1))
    (ROOT / "web/data.json").write_text(json.dumps({"config": c, "table": t, "rack": rack}))
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 3.7), width_ratios=[1.15, 1])
    names = ["both", "keep", "due", "daily"]
    text = {"both": "Wait and keep leftovers", "keep": "Cut every day, keep leftovers", "due": "Wait until the last safe day", "daily": "Cut every day"}
    a.barh(range(4), [t[p]["waste"] for p in names], color=["#d9480f" if p == "both" else "#d8cdbd" for p in names], height=0.62)
    for i, p in enumerate(names):
        a.text(t[p]["waste"] + 1.5, i, f"{t[p]['waste']:.0f}%, " + (f"waits {t[p]['waited']:.1f} days" if t[p]["waited"] else "no waiting"), va="center", fontsize=10)
    a.set_yticks(range(4), [text[p] for p in names])
    a.set(xlim=(0, 112), xticks=[])
    a.set_title("Steel that goes to scrap (simulated)", loc="left", fontsize=11, x=-0.5)
    x = list(busy)
    for p, col in (("daily", "#8a7d6b"), ("due", "#2b6777"), ("keep", "#e8a13a"), ("both", "#d9480f")):
        b.plot(x, [busy[n][p] for n in x], color=col, lw=2.2, marker="o", ms=4)
        b.text(4.1, busy[4][p] + {"keep": 2.2, "both": -2.6}.get(p, 0), {"daily": "Every day", "due": "Wait", "keep": "Keep", "both": "Both"}[p], color=col, va="center", fontsize=10)
    b.set(xlim=(0, 4.9), ylim=(0, 85), xticks=[0, 1, 2, 3, 4], xlabel="Orders a day for the same steel")
    b.set_title("Scrap, % of the steel", loc="left", fontsize=11)
    for q in (a, b):
        q.spines[["top", "right"]].set_visible(False)
    a.spines[["bottom", "left"]].set_visible(False)
    a.tick_params(left=False)
    fig.tight_layout(w_pad=3)
    fig.savefig(ROOT / "assets/plans.png", dpi=130)


if __name__ == "__main__":
    main()
