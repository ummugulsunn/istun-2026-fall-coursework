"""Draws the two-panel performance figure from results/summary.json.
Run from the assignment folder: python report/plots.py"""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.family": "serif", "font.serif": ["CMU Serif", "Times New Roman"],
                     "font.size": 9, "mathtext.fontset": "cm"})
d = json.load(open("results/summary.json"))
T, S = d["T"], d["summary"]
fig, axes = plt.subplots(1, 2, figsize=(6.7, 2.7))
for ax, key, title in zip(axes, ("wall", "cpu"), ("(a) Wall time", "(b) CPU time, all threads")):
    for a, color, style, label in (("busy", "#b03a2e", "s-", "Busy-wait + mutex"),
                                   ("cond", "#2b4c7e", "o--", "Condition variable")):
        ax.plot(T, [S[a][str(t)][key] * 1000 for t in T], style, color=color, lw=1.4, ms=4, label=label)
    ax.axvline(8, color="black", lw=0.6, ls=":")
    ax.set_xscale("log", base=2)
    ax.set_xticks(T, [str(t) for t in T])
    ax.set_ylim(0, ax.get_ylim()[1] * 1.08)
    ax.text(7.4, ax.get_ylim()[1] * 0.97, "8 cores", ha="right", va="top", fontsize=8)
    ax.set(xlabel="Number of threads", ylabel="Time (ms)")
    ax.set_title(title, fontsize=9.5)
    ax.grid(axis="y", lw=0.4, color="#dddddd")
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
h, l = axes[0].get_legend_handles_labels()
fig.legend(h, l, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.07))
fig.tight_layout()
fig.savefig("report/fig_performance.png", dpi=300, bbox_inches="tight")
