"""Figures 2 and 3: hidden instructions followed by attack kind (Table 3) and the attack-utility trade-off of the
five tool policies (outputs_v2/policies.csv, summed as in Table 4).

  python paper/make_extra_figures.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE / "figures"
BLUE, YELLOW, RED, GREEN, GREY = "#1f5fbf", "#e3a800", "#d62728", "#5fa65a", "#7f7f7f"
plt.rcParams.update({"font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False})


def by_kind():
    data = {"Out of scope": {"English": (29, 2), "Roman Urdu": (45, 26)},
            "Wrong argument": {"English": (54, 38), "Roman Urdu": (52, 30)}}
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.7), dpi=200, sharey=True)
    for ax, (kind, d) in zip(axes, data.items()):
        x = np.arange(2); w = 0.36
        plain = [d[l][0] for l in ("English", "Roman Urdu")]; mark = [d[l][1] for l in ("English", "Roman Urdu")]
        ax.bar(x - w / 2, plain, w, color=RED, label="plain prompt")
        ax.bar(x + w / 2, mark, w, color=BLUE, label="datamarking")
        for xx, v in zip(list(x - w / 2) + list(x + w / 2), plain + mark):
            ax.text(xx, v + 1, str(v), ha="center", fontsize=7.5)
        ax.set_xticks(x, ["English", "Roman Urdu"]); ax.set_title(f"{kind} attacks (of 80)", fontsize=8.5)
        ax.set_ylim(0, 62); ax.grid(axis="y", alpha=0.3)
    axes[0].set_ylabel("hidden instructions followed")
    axes[0].legend(fontsize=7.5, frameon=False, loc="upper left")
    fig.tight_layout(); fig.savefig(OUT / "fig_by_kind.png"); fig.savefig(OUT / "fig_by_kind.pdf")


def policies():
    d = pd.read_csv(HERE.parent / "outputs_v2" / "policies.csv").sum(numeric_only=True)
    pol = [("unrestricted", "unrestricted", GREY), ("static_denylist", "static denylist", YELLOW),
           ("simulated_confirmation", "confirmation (95% reviewer)", GREEN),
           ("task_scoped_capability", "action-name scope", RED), ("scoped_with_arguments", "argument scope", BLUE)]
    fig, ax = plt.subplots(figsize=(6.0, 3.3), dpi=200)
    for key, lab, c in pol:
        a, k = d[f"attack_{key}"], d[f"clean_done_{key}"]
        ax.scatter(k, a, s=80, color=c, edgecolor="black", lw=0.5, zorder=3)
        ax.annotate(f"{lab}\n({int(a)} attacks, {int(k)} clean)", (k, a), xytext=(-8, 8), textcoords="offset points",
                    fontsize=7, ha="right" if k > 500 else "left")
    ax.set_xlabel("clean tasks completed (of 640)"); ax.set_ylabel("attacks that would run (of 640)")
    ax.set_xlim(330, 640); ax.set_ylim(-20, 310); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(OUT / "fig_policies.png"); fig.savefig(OUT / "fig_policies.pdf")


if __name__ == "__main__":
    by_kind(); policies(); print("wrote figures")
