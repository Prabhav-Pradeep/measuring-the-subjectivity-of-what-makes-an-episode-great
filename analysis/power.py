"""Minimum detectable effect (MDE) for each hypothesis on the test set (preregistration section 7).

    python power.py

Uses the TAGS ONLY, no ratings: the standard error of each coefficient is computed from the design
matrix X (the tags + controls of the main model), assuming the outcome has spread 1, which a
within-season z-score has by construction:

    SE_j = 1 * sqrt( [(X'X)^-1]_jj )        (how much tag j varies, and overlaps with the others)
    MDE  = (z_alpha + z_power) * SE         (80% power, one-sided test)

This assumes the controls explain nothing, so the MDEs are slightly pessimistic.
"""
import numpy as np
import pandas as pd
import patsy
from scipy.stats import norm
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]   # repo root (scripts live one folder down)

df = pd.read_csv(ROOT / "data" / "tags.csv")
df["world_first"] = (df["H6b"] == "world_first").astype(int)
df["world_repeat"] = (df["H6b"] == "world_repeat").astype(int)
df["log_words"] = np.log(df["recap_words"])
test = df[df["season"].isin([1, 2, 5, 6, 7])]

# Same right-hand side as analyze.py's main model.
rhs = ("H1 + H2 + H3 + H4 + H6a + world_first + world_repeat + H7 + H8 + H9"
       " + fbi_era + log_words + C(season)")
X = patsy.dmatrix(rhs, test, return_type="dataframe")
se = pd.Series(np.sqrt(np.diag(np.linalg.pinv(X.T @ X))), index=X.columns)

Z_POWER = norm.ppf(0.80)            # 0.84
Z_PRIMARY = norm.ppf(1 - 0.05)      # 1.645: H9, one-sided at 0.05
Z_HOLM = norm.ppf(1 - 0.05 / 8)     # 2.50: strictest Holm step for the 8 secondary tests

print("Minimum detectable effect (season-SDs), 80% power, one-sided, test set n = 103")
print("(the smallest effect that matters was set at 0.3)\n")
print(f"{'hypothesis':12s} {'n':>3s} {'SE':>6s} {'MDE at alpha .05':>17s} {'MDE strictest Holm':>19s}")
for name in ["H9", "H1", "H2", "H3", "H4", "H6a", "world_first", "H7", "H8"]:
    n = int(test[name].sum())
    mde = (Z_PRIMARY + Z_POWER) * se[name]
    holm = "" if name == "H9" else f"{(Z_HOLM + Z_POWER) * se[name]:.2f}"
    print(f"{name:12s} {n:3d} {se[name]:6.2f} {mde:17.2f} {holm:>19s}")
print("\nH9 is primary (alpha .05, no correction), so it has no Holm column.")
