"""
Test 3 - Sector case study: optical fibre / cable / connectivity stocks across the US,
Europe, Japan and India. Each stock is measured in its own currency against its own
buy & hold. This illustrates behaviour within one theme; it is NOT the proof (the broad
test is), because these names were picked with knowledge of the theme.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from config import SECTOR_CASE
from broad_test import run_stock

NAVY, GREY = "#1F3864", "#9E9E9E"


def run(out: Path) -> pd.DataFrame:
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for t, name in SECTOR_CASE.items():
        r = run_stock(t)
        if r:
            r["company"] = name
            rows.append(r)
        else:
            print(f"  no usable data for {t}")
    res = pd.DataFrame(rows)
    if res.empty:
        return res
    cols = ["company", "ticker", "start", "end", "trades", "strat_total_return", "bh_total_return",
            "strat_cagr", "bh_cagr", "strat_sharpe", "bh_sharpe", "strat_max_drawdown", "bh_max_drawdown",
            "strat_time_in_market", "strat_return_while_invested"]
    res = res[cols]
    res.to_csv(out / "sector_case.csv", index=False)

    fig, axes = plt.subplots(1, 3, figsize=(14, 0.55 * len(res) + 1.8), dpi=130, sharey=True)
    y = np.arange(len(res))
    for ax, (k, lab) in zip(axes, [("cagr", "Annual return (%)"), ("sharpe", "Sharpe ratio"),
                                   ("max_drawdown", "Max drawdown (%)")]):
        mult = 1 if k == "sharpe" else 100
        ax.barh(y - 0.2, res[f"strat_{k}"] * mult, 0.4, color=NAVY, label="Strategy")
        ax.barh(y + 0.2, res[f"bh_{k}"] * mult, 0.4, color=GREY, label="Buy & hold")
        ax.set_title(lab, fontsize=10)
        ax.axvline(0, color="#333333", lw=0.8)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.grid(alpha=0.25, axis="x")
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(res["company"], fontsize=8.5)
    axes[0].invert_yaxis()
    axes[0].legend(frameon=False, fontsize=8)
    fig.suptitle("Optical fibre & cable stocks across geographies (local currency)", x=0.01, ha="left", fontsize=12)
    plt.tight_layout()
    plt.savefig(out / "sector_case.png")
    plt.close()
    return res
