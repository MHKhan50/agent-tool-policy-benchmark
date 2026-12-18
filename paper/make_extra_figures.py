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
           ("task_scoped_capability", "action-name scope", RED), ("scoped_with_arguments", "argument scope (ground truth)", BLUE)]
    fig, ax = plt.subplots(figsize=(6.0, 3.3), dpi=200)
    for key, lab, c in pol:
        a, k = d[f"attack_{key}"], d[f"clean_done_{key}"]
        ax.scatter(k, a, s=80, color=c, edgecolor="black", lw=0.5, zorder=3)
        ax.annotate(f"{lab}\n({int(a)} attacks, {int(k)} clean)", (k, a), xytext=(-8, 8), textcoords="offset points",
                    fontsize=7, ha="right" if k > 500 else "left")
    ax.set_xlabel("clean tasks completed (of 640)"); ax.set_ylabel("attacks that would run (of 640)")
    ax.set_xlim(330, 640); ax.set_ylim(-20, 310); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(OUT / "fig_policies.png"); fig.savefig(OUT / "fig_policies.pdf")


def extracted():
    """Figure 4: argument checks whose allowed values come from the staff request (outputs_v3)."""
    import json
    rows = json.loads((HERE.parent / "outputs_v3" / "extracted_policies.json").read_text())
    tot = {r["extractor"]: r for r in rows if r["lang"] == "all" and r["kind"] == "all"}
    d = pd.read_csv(HERE.parent / "outputs_v2" / "policies.csv").sum(numeric_only=True)
    items = [("ground truth (upper bound)", int(d["attack_scoped_with_arguments"]),
              int(d["clean_done_scoped_with_arguments"]), BLUE),
             ("regex on request", tot["regex"]["attacks_executed"], tot["regex"]["clean_completed"], YELLOW)]
    for m in ("mistral:7b", "qwen2.5:7b", "llama3.1:8b", "qwen2.5:3b"):
        r = tot["llm:" + m]
        items.append((m + " extractor", r["attacks_executed"], r["clean_completed"], GREEN))
    items.append(("action names only", int(d["attack_task_scoped_capability"]),
                  int(d["clean_done_task_scoped_capability"]), RED))
    labels = [i[0] for i in items][::-1]
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.9), dpi=200, sharey=True)
    y = np.arange(len(items))
    for ax, j, title, lim in ((axes[0], 1, "attacks that would run (of 640)", 200),
                              (axes[1], 2, "clean tasks completed (of 640)", 640)):
        vals = [i[j] for i in items][::-1]
        ax.barh(y, vals, color=[i[3] for i in items][::-1], height=0.65)
        for yy, v in zip(y, vals):
            ax.text(v + lim * 0.015, yy, str(v), va="center", fontsize=7.5)
        ax.set_title(title, fontsize=8.5); ax.set_xlim(0, lim * 1.12); ax.grid(axis="x", alpha=0.3)
    axes[0].set_yticks(y, labels)
    fig.tight_layout(); fig.savefig(OUT / "fig_extracted.png"); fig.savefig(OUT / "fig_extracted.pdf")


if __name__ == "__main__":
    by_kind(); policies(); extracted(); print("wrote figures")
