"""Figure 1: P0->P2 drop in conditional adjective accuracy (LLM set). Usage: python fig_drop.py fig_drop.tsv out.pdf"""
import sys, csv
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
rows = list(csv.DictReader(open(sys.argv[1]), delimiter="\t"))
plt.rcParams.update({"font.family": "serif", "font.serif": ["TeX Gyre Termes", "Times New Roman", "DejaVu Serif"], "font.size": 9, "pdf.fonttype": 42})
fig, ax = plt.subplots(figsize=(3.1, 1.5))
for i, r in enumerate(rows):
    y = len(rows) - 1 - i
    c = "#1f4e99" if r["role"] == "main" else "#9a9a9a"
    d, lo, hi = float(r["drop"]), float(r["lo"]), float(r["hi"])
    ax.plot([lo, hi], [y, y], color=c, lw=1.6)
    ax.plot(d, y, "o", color=c, ms=4.5)
    ax.text(hi + 1.5, y, f"{d:.1f}", va="center", fontsize=7.5)
ax.set_yticks(range(len(rows)))
ax.set_yticklabels([f"{r['model']} ({r['task']})" for r in rows][::-1], fontsize=7.5)
ax.set_xlim(0, 80); ax.set_xlabel("drop P0→P2, percentage points", fontsize=8)
ax.grid(axis="x", color="#dddddd", lw=0.6); ax.set_axisbelow(True)
for s in ["top", "right"]: ax.spines[s].set_visible(False)
fig.tight_layout(pad=0.2); fig.savefig(sys.argv[2])
