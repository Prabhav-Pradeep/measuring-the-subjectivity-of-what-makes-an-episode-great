import numpy as np 
import pandas as pd 
FAKE = True
df = pd.read_csv("tags.csv")
if FAKE:
    rng = np.random.default_rng(0)
    df["rating"] = rng.normal(loc=8.0, scale=0.4, size= df.shape[0])
print(f"{df.shape}\n")
print(df[["season", "episode", "rating"]].head())
df["z"] = (df["rating"] - df.groupby("season")["rating"].transform("mean"))/(df.groupby("season")["rating"].transform("std"))
print(df.groupby("season")["z"].agg(["mean", "std"]))

df["world_first"] = (df["H6b"] == "world_first").astype(int)
df["world_repeat"] = (df["H6b"] == "world_repeat").astype(int)
df["log_words"] = np.log(df["recap_words"])

test = df[df["season"].isin([1,2,5,6,7])]
print(len(test))
x_count = test[["H1","H2","H3","H4","H6a","world_first","world_repeat","H7","H8","H9","fbi_era"]].sum()
print(x_count)

import statsmodels.formula.api as smf
formula = "z ~ H1 + H2 + H3 + H4 + H6a + world_first + world_repeat + H7 + H8 + H9 + fbi_era + log_words + C(season)"
model = smf.ols(formula, data=test).fit(cov_type="HC3")
print(model.summary())

DIRECTION = {"H9": +1, "H1": -1, "H2": +1, "H3": +1, "H4": +1,
             "H6a": +1, "world_first": +1, "H7": +1, "H8": +1}
hypo = []
coef = []
ci_low = []
ci_high = []
p_one_sided = []
for name in DIRECTION:
    coeff = model.params[name]
    p2 = model.pvalues[name]
    if np.sign(coeff) == DIRECTION[name]:
        p1 = p2/2
    else:
        p1 = 1-p2/2
    lower, upper = model.conf_int().loc[name]
    hypo.append(name)
    coef.append(coeff)
    ci_low.append(lower)
    ci_high.append(upper)
    p_one_sided.append(p1)
data = {
    "hypothesis":hypo,
    "coef":coef,
    "ci_low":ci_low,
    "ci_high":ci_high,
    "p_one_sided":p_one_sided
}
resultant_df = pd.DataFrame(data)
print(resultant_df)

from statsmodels.stats.multitest import multipletests
# H9 is primary (tested alone); the other 8 are secondary and Holm-corrected together.
# Selected by name, so reordering DIRECTION can't let the wrong hypothesis skip the correction.
secondary = resultant_df["hypothesis"] != "H9"
reject, p_adj, _, _ = multipletests(resultant_df.loc[secondary, "p_one_sided"], alpha=0.05, method="holm")
resultant_df["p_adj"] = resultant_df["p_one_sided"]          # H9 keeps its own p
resultant_df.loc[secondary, "p_adj"] = p_adj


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


resultant_df["verdict"] = resultant_df.apply(verdict, axis=1)
print(resultant_df.round(3).to_string(index=False))
