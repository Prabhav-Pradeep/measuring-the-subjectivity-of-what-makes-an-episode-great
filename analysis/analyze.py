import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.multitest import multipletests

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]   # repo root (scripts live one folder down)

FAKE = False   # True = random ratings, for testing the code without seeing real results
# Which seasons to analyse:  python analyze.py        -> test set (confirmatory)
#                            python analyze.py s34    -> source set S3-4 (in-sample, where the hunches came from)
IN_SAMPLE = len(sys.argv) > 1 and sys.argv[1].lower() == "s34"
SEASONS = [3, 4] if IN_SAMPLE else [1, 2, 5, 6, 7]
LABEL = "SOURCE SET, seasons 3-4 (IN-SAMPLE)" if IN_SAMPLE else "TEST SET, seasons 1, 2, 5, 6, 7"


def section(title):
    print(f"\n{'=' * 70}\n{title}\n{'=' * 70}")


# ---------------------------------------------------------------- 1. tags + ratings
df = pd.read_csv(ROOT / "data" / "tags.csv")
if FAKE:
    rng = np.random.default_rng(0)
    df["rating"] = rng.normal(loc=8.0, scale=0.4, size=df.shape[0])
else:
    ratings = pd.read_csv(
        ROOT.parent / "GAN_idea_for_script_writing/tv-script-critic/data/raw/imdb/title.ratings.tsv.gz",
        sep="\t",          # IMDb files are tab-separated, not comma-separated
        na_values="\\N",   # IMDb writes missing values as \N
    )
    ratings = ratings[ratings["tconst"].isin(df["tconst"])]
    assert len(ratings) == 151, f"only {len(ratings)} of 151 episodes have a rating"
    df = df.merge(ratings[["tconst", "averageRating", "numVotes"]], on="tconst", how="left")
    df["rating"] = df["averageRating"]
    assert df["rating"].notna().all()

section(f"DATA ({'FAKE ratings' if FAKE else 'real IMDb ratings'})")
print(f"Episodes: {df.shape[0]}   Columns: {df.shape[1]}")
if not FAKE:
    print(f"Votes per episode: median {df['numVotes'].median():.0f}, "
          f"min {df['numVotes'].min():.0f}, max {df['numVotes'].max():.0f}")

# ---------------------------------------------------------------- 2. within-season z-scores
season_rating = df.groupby("season")["rating"]
df["z"] = (df["rating"] - season_rating.transform("mean")) / season_rating.transform("std")
check = df.groupby("season")["z"].agg(["mean", "std"])
assert (check["mean"].abs() < 1e-9).all() and np.allclose(check["std"], 1)
print("z-scores: mean 0 and SD 1 within every season (checked)")

# ---------------------------------------------------------------- 3. features + test set
df["world_first"] = (df["H6b"] == "world_first").astype(int)
df["world_repeat"] = (df["H6b"] == "world_repeat").astype(int)
df["log_words"] = np.log(df["recap_words"])
# Exploratory control: season premieres and finales (Red John episodes cluster there)
df["premiere"] = (df["episode"] == 1).astype(int)
df["finale"] = (df["episode"] == df.groupby("season")["episode"].transform("max")).astype(int)
df["premiere_finale"] = df["premiere"] + df["finale"]

test = df[df["season"].isin(SEASONS)]
assert len(test) == (48 if IN_SAMPLE else 103)

section(f"TAGGED EPISODES: {LABEL}; n = {len(test)}")
TAGS = ["H1", "H2", "H3", "H4", "H6a", "world_first", "world_repeat", "H7", "H8", "H9", "fbi_era"]
counts = test[TAGS].sum()
for tag, n in counts.items():
    print(f"  {tag:13s} {n:3d}")

# ---------------------------------------------------------------- 4. the regression
formula = ("z ~ H1 + H2 + H3 + H4 + H6a + world_first + world_repeat + H7 + H8 + H9"
           " + fbi_era + log_words + C(season)")
model = smf.ols(formula, data=test).fit(cov_type="HC3")

section(f"REGRESSION (OLS, HC3 robust standard errors): {LABEL}")
print(model.summary())

# ---------------------------------------------------------------- 5. one-sided p, Holm, verdicts
DIRECTION = {"H9": +1, "H1": -1, "H2": +1, "H3": +1, "H4": +1,
             "H6a": +1, "world_first": +1, "H7": +1, "H8": +1}
rows = []
for name, direction in DIRECTION.items():
    coeff = model.params[name]
    p2 = model.pvalues[name]
    p1 = p2 / 2 if np.sign(coeff) == direction else 1 - p2 / 2
    lower, upper = model.conf_int().loc[name]
    rows.append({"hypothesis": name, "n_tagged": int(counts[name]), "coef": coeff,
                 "ci_low": lower, "ci_high": upper, "p_one_sided": p1})
results = pd.DataFrame(rows)

# H9 is primary (tested alone); the other 8 are secondary and Holm-corrected together.
# Selected by name, so reordering DIRECTION can't let the wrong hypothesis skip the correction.
secondary = results["hypothesis"] != "H9"
_, p_adj, _, _ = multipletests(results.loc[secondary, "p_one_sided"], alpha=0.05, method="holm")
results["p_adj"] = results["p_one_sided"]          # H9 keeps its own p
results.loc[secondary, "p_adj"] = p_adj


def verdict(row):
    if row["hypothesis"] in ["H4", "H6a", "world_first"]:
        return "can't tell (unreliable tag)"
    if DIRECTION[row["hypothesis"]] == 1:
        if row["ci_low"] > 0 and row["p_adj"] < 0.05:
            return "supported, but smaller than 0.3" if row["ci_high"] < 0.3 else "supported"
        elif row["ci_high"] < 0.3:
            return "dropped"
        else:
            return "can't tell"
    else:   # H1 predicts lower ratings: mirror the rules
        if row["ci_high"] < 0 and row["p_adj"] < 0.05:
            return "supported, but smaller than 0.3" if row["ci_low"] > -0.3 else "supported"
        elif row["ci_low"] > -0.3:
            return "dropped"
        else:
            return "can't tell"


results["verdict"] = results.apply(verdict, axis=1)

section(f"VERDICTS: {LABEL} (effects in season-SDs; H9 primary, the rest Holm-corrected)")
if IN_SAMPLE:
    print("IN-SAMPLE: these are the episodes the hunches came from. Descriptive only; not a test.\n")
print(f"{'hypothesis':12s} {'n':>3s} {'effect':>7s}   {'95% CI':^17s} {'p (1-sided)':>11s} {'p (adj)':>8s}   verdict")
for _, r in results.iterrows():
    print(f"{r['hypothesis']:12s} {r['n_tagged']:3d} {r['coef']:+7.2f}   "
          f"[{r['ci_low']:+.2f}, {r['ci_high']:+.2f}]  {r['p_one_sided']:11.3f} {r['p_adj']:8.3f}   {r['verdict']}")
print("\nH1 predicts LOWER ratings; all others predict HIGHER. H5 (Cho) not tested (Amendment 6).")

out = ("results_fake" if FAKE else "results") + ("_s34" if IN_SAMPLE else "") + ".csv"
results.round(4).to_csv(ROOT / "analysis" / out, index=False)
print(f"\nSaved -> {out}")

if not IN_SAMPLE:
    section("EXPLORATORY: H4' (H4 without Red John episodes), test set")
    no_rj = test[test["red_john"]==0]
    model_no_rj = smf.ols(formula, data=no_rj).fit(cov_type="HC3")
    effect = model_no_rj.params["H4"]
    lower, upper = model_no_rj.conf_int().loc["H4"]
    print(f"Episodes without Red John: {len(no_rj)}   tagged H4: {no_rj['H4'].sum()}")
    print(f"H4 effect: {effect:+.2f}  [{lower:+.2f}, {upper:+.2f}]")

    section("EXPLORATORY: Red John instead of H4, test set")
    formula_rj = formula.replace("H4", "red_john")
    model_rj = smf.ols(formula_rj, data = test).fit(cov_type="HC3")
    effect_rj = model_rj.params["red_john"]
    lower_rj, upper_rj = model_rj.conf_int().loc["red_john"]
    p2_rj = model_rj.pvalues["red_john"]
    p1_rj = p2_rj / 2 if effect_rj > 0 else 1 - p2_rj / 2
    print(f"Test episodes: {len(test)}   tagged Red John: {test['red_john'].sum()}")
    print(f"Red John effect: {effect_rj:+.2f}  [{lower_rj:+.2f}, {upper_rj:+.2f}]   p (1-sided) = {p1_rj:.3f}")
    
    section("EXPLORATORY: Red John, controlling for premiere/finale, test set")
    model_pf = smf.ols(formula_rj + " + premiere_finale", data=test).fit(cov_type="HC3")
    ci_pf = model_pf.conf_int()
    for name in ["red_john", "premiere_finale"]:
        e, p2 = model_pf.params[name], model_pf.pvalues[name]
        p1 = p2 / 2 if e > 0 else 1 - p2 / 2
        print(f"{name:16s} n={int(test[name].sum()):3d}   effect {e:+.2f}  "
              f"[{ci_pf.loc[name, 0]:+.2f}, {ci_pf.loc[name, 1]:+.2f}]   p (1-sided) = {p1:.3f}")
