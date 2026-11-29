from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]   # repo root (scripts live one folder down)

IMDB = ROOT.parent / "GAN_idea_for_script_writing/tv-script-critic/data/raw/imdb"
SHOW_ID = "tt1196946"

episodes = pd.read_csv(f"{IMDB}/title.episode.tsv.gz", sep="\t", na_values="\\N")

mentalist = episodes[episodes["parentTconst"] == SHOW_ID]
print(f"length of rows: {mentalist.shape[0]}")

basics = pd.read_csv(f"{IMDB}/title.basics.tsv.gz", sep="\t", na_values="\\N",
                     usecols=["tconst", "primaryTitle"], quoting=3)

result = mentalist.merge(basics, on="tconst", how= "left")
assert len(result) == 151, "episode count changed"
print(result.head())
print(result["primaryTitle"].isna().sum())

result["seasonNumber"] = result["seasonNumber"].astype(int)
result["episodeNumber"] = result["episodeNumber"].astype(int)

result = result.sort_values(["seasonNumber", "episodeNumber"])
result = result[["tconst","seasonNumber","episodeNumber","primaryTitle"]]

result.to_csv(ROOT / "data" / "episodes.csv", index = False)

print(result["seasonNumber"].value_counts().sort_index())