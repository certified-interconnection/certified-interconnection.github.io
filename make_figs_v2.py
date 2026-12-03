"""Figures for the site from committed result files (no numbers typed in by hand).
  fig5_cluster_vs_queue.png  total MW admitted, first-come vs cluster choice, four grids (cluster-screen e4)
  fig6_withdrawal.png        how far other projects' shares move when one withdraws: Shapley vs DFAX (cluster-values v1b)
Run: python make_figs_v2.py"""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

H = os.path.expanduser("~")
OUT = os.path.dirname(os.path.abspath(__file__))
BLUE, ORANGE, INK, MUTED, GRID = "#2a78d6", "#eb6834", "#1a1a1a", "#6f6f6a", "#e4e1da"
plt.rcParams.update({"font.family": "DejaVu Sans Mono", "font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False})

# ---- fig5
e4 = json.load(open(f"{H}/cluster-screen/results/e4_when_cluster.json"))["summary"]["per_case"]
names = {"case30": "IEEE 30", "case118": "IEEE 118", "case_illinois200": "Illinois 200", "case300": "IEEE 300"}
cases = list(names)
q = np.array([e4[c]["total_mw_serial"] for c in cases]); cl = np.array([e4[c]["total_mw_cluster"] for c in cases])
fig, axs = plt.subplots(1, 4, figsize=(9.6, 3.3))
for ax, c, a, b in zip(axs, cases, q, cl):
    ax.bar([0], [a], width=0.6, color=ORANGE, edgecolor="white", linewidth=2)
    ax.bar([1], [b], width=0.6, color=BLUE, edgecolor="white", linewidth=2)
    ax.text(1, b, f"+{100 * (b / a - 1):.0f}%", ha="center", va="bottom", color=INK, fontsize=10)
    ax.set_xticks([0, 1], ["first\ncome", "cluster\nchoice"], fontsize=8.5)
    ax.set_title(f"{names[c]}\n{e4[c]['n']} clusters", fontsize=9.5, color=INK)
    ax.set_ylim(0, b * 1.18); ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
    ax.tick_params(axis="y", labelsize=8)
axs[0].set_ylabel("total MW admitted (AC N-1 secure)")
fig.tight_layout(); fig.savefig(f"{OUT}/fig5_cluster_vs_queue.png", dpi=200, facecolor="white"); plt.close(fig)

# ---- fig6
fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.5), sharey=True)
for ax, case, label in zip(axs, ["case30", "case118"], ["IEEE 30", "IEEE 118"]):
    d = json.load(open(f"{H}/cluster-values/results/v1b_{case}.json"))
    ok = [r for r in d["records"] if r["status"] == "ok"]
    sh = np.sort([w["shapley_max_share_change"] for r in ok for w in r["withdrawal"] if "shapley_max_share_change" in w])
    df = np.sort([w["dfax_max_share_change"] for r in ok for w in r["withdrawal"]])
    for x, col, nm in ((sh, BLUE, "Shapley (value-based)"), (df, ORANGE, "DFAX-style (flow on the worst element)")):
        y = 1 - np.arange(len(x)) / len(x)
        ax.step(100 * x, 100 * y, where="post", color=col, lw=2, label=nm)
    ax.set_title(f"{label}: {len(ok)} clusters, {len(df)} withdrawals", fontsize=9.5, color=INK)
    ax.grid(True, color=GRID); ax.set_axisbelow(True); ax.set_xlim(0, 100)
axs[0].set_ylabel("% of withdrawals, at least x")
fig.supxlabel("largest shift in any other project's share when one withdraws (percentage points)", fontsize=9.5, color=INK)
axs[1].legend(frameon=False, fontsize=8.5, loc="upper right")
fig.tight_layout(); fig.savefig(f"{OUT}/fig6_withdrawal.png", dpi=200, facecolor="white"); plt.close(fig)
print("ok")
