"""The write-up's chart: every effect with its 95% CI, against 0 and the 0.3 line.

    python make_chart.py      -> chart.png

Confirmatory numbers come from results.csv (made by analyze.py). The two exploratory Red John
rows are copied from analyze.py's printed output, since it doesn't save them to a file.
"""
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]   # repo root (scripts live one folder down)

LABELS = {"H9": "H9 rival con (primary)", "H1": "H1 domestic murder", "H2": "H2 personal life",
          "H3": "H3 FBI involved", "H4": "H4 returning / Red John", "H6a": "H6a rural",
          "world_first": "H6b new world", "H7": "H7 criminal past", "H8": "H8 young girl"}
UNRELIABLE = {"H4", "H6a", "world_first"}
EXPLORATORY = [   # (label, n, effect, ci_low, ci_high), from analyze.py's EXPLORATORY sections
    ("Red John", 22, 1.33, 0.70, 1.96),
    ("Red John, premiere/finale controlled", 22, 1.04, 0.25, 1.84),
]

BLUE, ORANGE = "#257de0", "#f47230"   # validated pair (dataviz palette slots 1 and 2)
INK, INK2, GRID = "#191919", "#666666", "#e5e5e5"

res = pd.read_csv(ROOT / "analysis" / "results.csv")
rows = [(LABELS[r.hypothesis], r.n_tagged, r.coef, r.ci_low, r.ci_high,
         "unreliable" if r.hypothesis in UNRELIABLE else "reliable") for r in res.itertuples()]
rows += [(lab, n, e, lo, hi, "exploratory") for lab, n, e, lo, hi in EXPLORATORY]
rn = next(r[1] for r in rows if r[0].startswith("H4"))
assert rn == EXPLORATORY[0][1], "Red John n should match H4's n on the test set"

fig, ax = plt.subplots(figsize=(8, 5.6), dpi=200)
gap = 0.8                                  # extra space before the exploratory block
ys = [-(i + (gap if kind == "exploratory" else 0)) for i, (*_, kind) in enumerate(rows)]

for y, (label, n, e, lo, hi, kind) in zip(ys, rows):
    color = ORANGE if kind == "exploratory" else BLUE
    ax.plot([lo, hi], [y, y], color=color, lw=2, solid_capstyle="round", zorder=2)
    ax.scatter(e, y, s=64, zorder=3, linewidths=2, edgecolors=color,
               facecolors="white" if kind == "unreliable" else color)
    ax.text(2.75, y, f"{e:+.2f}", va="center", ha="right", fontsize=9, color=INK2)

ax.set_yticks(ys)
ax.set_yticklabels([f"{label}  (n={n})" for label, n, *_ in rows], fontsize=9.5, color=INK)
ax.get_yticklabels()[0].set_fontweight("bold")

ax.axvline(0, color=INK2, lw=1, zorder=1)
for x in (-0.3, 0.3):
    ax.axvline(x, color=INK2, lw=1, ls=(0, (2, 3)), zorder=1)
ax.text(0.3, 0.9, " 0.3 = smallest effect\n that matters", fontsize=8, color=INK2, va="bottom")
ax.axhline(-(len(res) - 1) - 0.5 - gap / 2, color=GRID, lw=1)
ax.text(-2.2, ys[len(res)] + 0.55, "EXPLORATORY (not preregistered)", fontsize=8, color=INK2)

ax.set_xlim(-2.2, 2.8)
ax.set_ylim(ys[-1] - 0.7, 1.6)
ax.set_xlabel("Effect on rating, in season-SDs (dot = estimate, line = 95% CI)", fontsize=9, color=INK2)
ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color(GRID)
ax.tick_params(axis="x", colors=INK2, length=0)
ax.tick_params(axis="y", colors=INK, length=0)

# Legend: marker fill says whether the tag passed the hand-check (identity isn't color alone).
h = [ax.scatter([], [], s=50, color=BLUE, linewidths=2, edgecolors=BLUE),
     ax.scatter([], [], s=50, facecolors="white", linewidths=2, edgecolors=BLUE),
     ax.scatter([], [], s=50, color=ORANGE, linewidths=2, edgecolors=ORANGE)]
ax.legend(h, ["tag passed hand-check", "tag failed hand-check", "exploratory"],
          loc="lower right", fontsize=8, frameon=False, bbox_to_anchor=(1.0, -0.17), ncol=3)

ax.set_title("Only Red John moves the ratings\n", loc="left", fontsize=12.5, color=INK,
             fontweight="bold")
ax.text(0, 1.035, "Test set: seasons 1, 2, 5, 6, 7 (103 episodes). Effect vs. the rest of the same season.",
        transform=ax.transAxes, fontsize=8.5, color=INK2)

fig.tight_layout()
fig.savefig(ROOT / "analysis" / "chart.png", facecolor="white", bbox_inches="tight")
print("Saved -> chart.png")
