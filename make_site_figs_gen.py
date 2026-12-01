"""Site figures for the generalization section (same line-art style as make_site_figs.py).
Every number is read from a committed result file. Run: python make_site_figs_gen.py -> assets/f_scale.svg, f_breaker.svg"""
import json, re
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

H = Path.home()
OUT = Path(__file__).resolve().parent / "assets"
K = "#111111"
plt.rcParams.update({
    "font.family": "DejaVu Sans Mono", "font.size": 9.5, "text.color": K, "axes.labelcolor": K,
    "axes.edgecolor": K, "xtick.color": K, "ytick.color": K, "axes.linewidth": 0.9,
    "axes.facecolor": "none", "figure.facecolor": "none", "savefig.transparent": True,
    "axes.spines.top": False, "axes.spines.right": False, "hatch.color": K, "hatch.linewidth": 0.6,
    "legend.frameon": False, "svg.fonttype": "none"})
MONO = "ui-monospace, 'SF Mono', Menlo, Consolas, 'DejaVu Sans Mono', monospace"
J = lambda p: json.load(open(p, encoding="utf-8"))


def save(fig, name):
    fig.tight_layout(); fig.savefig(OUT / f"{name}.svg"); plt.close(fig)
    t = (OUT / f"{name}.svg").read_text(encoding="utf-8")
    t = re.sub(r"font-family:[^;\"]*", "font-family:" + MONO, t)
    t = re.sub(r'font-family="[^"]*"', 'font-family="' + MONO.replace('"', "'") + '"', t)
    (OUT / f"{name}.svg").write_text(t, encoding="utf-8"); print("wrote", name)


# scalable selection: total MW and AC-secure jobs per method, IEEE 118 and IEEE 300
meth = [("first_come", "first\ncome"), ("dc_repair", "DC +\nrepair"), ("constraint_generation", "constraint\ngeneration"),
        ("local_search", "local\nsearch"), ("dc_pick", "DC pick\n(unchecked)")]
fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
for a, case, title in zip(ax, ["case118", "case300"], ["IEEE 118", "IEEE 300"]):
    S = J(H / f"certinter/ge-scale/results/scale_{case}.json"); n = len(S["jobs"])
    for i, (m, lab) in enumerate(meth):
        tot = sum(j["methods"][m]["mw"] for j in S["jobs"]); sec = sum(bool(j["methods"][m].get("ac_secure_full")) for j in S["jobs"])
        a.bar(i, tot, 0.6, fill=False, edgecolor=K, lw=1.0, hatch="xxxx" if m == "dc_pick" else ("////" if m == "local_search" else ""))
        a.text(i, tot * 1.02 + 200, f"{tot/1000:.1f}k\n{sec}/{n}", ha="center", fontsize=7.8)
    a.set_xticks(range(len(meth)), [l for _, l in meth], fontsize=7.6); a.set_title(f"{title}: MW admitted, AC-secure jobs", fontsize=9.5)
    a.set_ylim(0, a.get_ylim()[1] * 1.2)
ax[0].set_ylabel("total MW over 22 jobs")
save(fig, "f_scale")

# Texas 2,000: outages the linear check calls safe but AC rejects, by outage type
B = J(H / "certinter/ge-real/results/breaker_case_ACTIVSg2000.json")["seasons"]["summer_peak"]
sets = [("P1", "single line"), ("P2", "bus fault"), ("P4", "stuck breaker\n(sample)"), ("P7", "common tower")]
fig, ax = plt.subplots(figsize=(9, 3.2)); w = 0.36
for i, (k, lab) in enumerate(sets):
    ins, miss, n = B[k]["ac_insecure"], B[k]["dc_secure_ac_insecure"], B[k]["n"]
    ax.bar(i - w / 2, ins, w, fill=False, edgecolor=K, lw=1.0, label="AC says unsafe" if i == 0 else None)
    ax.bar(i + w / 2, miss, w, fill=False, edgecolor=K, lw=1.0, hatch="////", label="DC says safe anyway" if i == 0 else None)
    ax.text(i - w / 2, ins + 6, str(ins), ha="center", fontsize=8.5); ax.text(i + w / 2, miss + 6, str(miss), ha="center", fontsize=8.5)
ax.set_xticks(range(4), [f"{l}\nof {B[k]['n']:,}" for k, l in sets], fontsize=8.5); ax.set_ylabel("outage cases, summer peak")
ax.set_ylim(0, 360); ax.legend(loc="upper left")
save(fig, "f_breaker")

# queue model: median years to operation and share that connects, today vs each change (exploratory scenario model)
Q = J(H / "certinter/ge-queue/results/queue_impact.json")["headline"]
order = [("baseline", "today"), ("speed_2x", "studies\n2x faster"), ("restudy_50pct_fewer", "half the\nrestudies"),
         ("combined_conservative", "combined\n(low)"), ("combined_certified", "combined\n(certified)")]
fig, ax = plt.subplots(1, 2, figsize=(9, 3.3))
for a, key, lab, fmt in [(ax[0], "median_cod_years", "median years, request to operation", "{:.2f}"),
                         (ax[1], "completion_share", "% of requests that connect", "{:.1f}%")]:
    v = [Q[k][key]["median"] * (100 if key == "completion_share" else 1) for k, _ in order]
    lo = [v[i] - Q[k][key]["p05"] * (100 if key == "completion_share" else 1) for i, (k, _) in enumerate(order)]
    hi = [Q[k][key]["p95"] * (100 if key == "completion_share" else 1) - v[i] for i, (k, _) in enumerate(order)]
    a.bar(range(len(order)), v, 0.6, fill=False, edgecolor=K, lw=1.0, hatch="////" if key == "median_cod_years" else "")
    a.errorbar(range(len(order)), v, yerr=[lo, hi], fmt="none", ecolor=K, elinewidth=0.9, capsize=3)
    for i, x in enumerate(v): a.text(i, x + hi[i] + max(v) * 0.03, fmt.format(x), ha="center", fontsize=8)
    a.set_xticks(range(len(order)), [l for _, l in order], fontsize=7.8); a.set_ylabel(lab); a.set_ylim(0, max(v) * 1.3)
save(fig, "f_queue")
