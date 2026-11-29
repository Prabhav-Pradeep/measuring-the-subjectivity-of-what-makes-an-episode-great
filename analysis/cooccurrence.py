"""Which tags appear together in the same episodes? (preregistration section 7)

    python cooccurrence.py

Uses the tags only, no ratings. If two tags almost always appear together, their effects in the
regression can't be told apart, and the write-up has to say so.
"""
from itertools import combinations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]   # repo root (scripts live one folder down)
pd.set_option("display.width", 200)
TAGS = ["H1", "H2", "H3", "H4", "red_john", "H6a", "world_first", "H7", "H8", "H9"]
STRONG = 0.5   # flag pairs whose correlation is above this


def section(title):
    print(f"\n{'=' * 70}\n{title}\n{'=' * 70}")


# TODO 1: read tags.csv into df
df = pd.read_csv(ROOT / "data" / "tags.csv")

# TODO 2: make the world_first column (1 if H6b == "world_first", else 0), as in analyze.py
df["world_first"] = (df["H6b"]=="world_first").astype(int)

# TODO 3: keep only the test seasons (1, 2, 5, 6, 7) in `test`
test = df[df["season"].isin([1, 2, 5, 6, 7])]

t = test[TAGS]

# TODO 4: the co-occurrence matrix: episodes where BOTH tags are 1.
#         One line: transpose t, then matrix-multiply it with t (the @ operator).
#         The diagonal should equal each tag's own count.
co = t.T@(t)
section("CO-OCCURRENCE: episodes with both tags (test set, n = 103)")
print(co)

# TODO 5: the correlation matrix of t, rounded to 2 decimals
corr = t.corr().round(2)
section("CORRELATION between tags (-1 to +1)")
print(corr)

section(f"STRONG PAIRS (correlation above {STRONG})")
found = False
for a, b in combinations(TAGS, 2):
    # TODO 6: if corr between a and b is above STRONG, print the pair, the correlation,
    #         and how many episodes have both (from co). Set found = True.
    #         Hint: corr.loc[a, b] and co.loc[a, b]
    if corr.loc[a,b]>STRONG:
        print(f"{a} & {b}: correlation {corr.loc[a, b]:.2f}, {co.loc[a, b]} episodes with both")
        found = True
if not found:
    print("none")
