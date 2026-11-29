"""Draw the 30 hand-check episodes and make a blank sheet for Prabhav to fill in.

    python make_handcheck.py

Writes:
  handcheck.csv          one row per episode, one blank column per tag: Prabhav fills these in
  handcheck_recaps.md    the 30 recaps to read, in the same order

Rules (preregistration section 6, Amendment 3 item 4e):
- Random 30, fixed seed, drawn from all 151 episodes EXCEPT the 21 seen during prompt tuning
  (the four pilot sets + S4E03), because those would make the agreement look better than it is.
- Fill the sheet from the recap and your memory BEFORE looking at the model's tags for these
  episodes. The model's answers are compared against yours afterwards.
"""
import random

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]   # repo root (scripts live one folder down)
HC = ROOT / "handcheck"

SEED = 2026
N = 30

# Copied from tag_episodes.py so this script doesn't need Ollama's dependencies.
PILOT_SETS = {"practice": 7, "check": 8, "check2": 9, "check3": 10}

# One column per tag the derive step produces. Allowed values in brackets.
TAG_COLUMNS = {
    "H1_motive_domestic": "yes/no: motive involves an affair or the victim's spouse/partner",
    "H1_suburban_family": "yes/no: victim is from a suburban family",
    "H2_personal_life": "yes/no: someone from a MAIN character's personal life appears",
    "H3_fbi_involved": "yes/no: FBI agents work/take over/obstruct the case (CBI era)",
    "H4_returning": "yes/no: criminal/case/antagonist from an earlier episode returns",
    "H4_red_john": "yes/no: Red John or his network plays a part",
    "H6a_setting": "rural/suburban/urban/unclear: where the main crime happens",
    "H6b_world": "name of the specialised world (e.g. orchestra), or none",
    "H7_criminal_past": "yes/no: victim/suspect/victim's family has a criminal past",
    "H8_young_girl": "yes/no: girl under ~12 with a real role",
    "H8b_jane_interacts": "yes/no: Jane interacts with her",
    "H9_rival_con": "yes/no: someone other than Jane runs a con (psychic, cult, grifter, fake cure)",
}


def main():
    eps = pd.read_csv(ROOT / "data" / "fanwiki.csv")

    # Rebuild the pilot sets exactly as tag_episodes.py draws them.
    source = eps[eps["season"].isin([3, 4])]
    used = []
    for seed in PILOT_SETS.values():
        rest = [i for i in source.index if i not in used]
        used += random.Random(seed).sample(rest, 5)
    seen = set(eps.loc[used, "tconst"])
    seen |= set(eps[(eps["season"] == 4) & (eps["episode"] == 3)]["tconst"])
    assert len(seen) == 21, len(seen)

    pool = eps[~eps["tconst"].isin(seen)]
    # S3E23 and S3E24 share one two-part fan-wiki page, so S3E23's recap was seen in tuning too.
    # Such episodes are skipped and the next draw from the same random sequence takes their place
    # (the first 30 draws of a 31-draw sample are the same as a 30-draw sample).
    seen_recaps = set(eps[eps["tconst"].isin(seen)]["recap"])
    draws = random.Random(SEED).sample(list(pool.index), N + 5)
    fresh = [i for i in draws if eps.loc[i, "recap"] not in seen_recaps][:N]
    skipped = [f"S{eps.loc[i, 'season']}E{eps.loc[i, 'episode']:02d}" for i in draws[:N]
               if eps.loc[i, "recap"] in seen_recaps]
    print("skipped (recap shared with a tuning episode):", skipped)
    chosen = pool.loc[sorted(fresh)]

    sheet = chosen[["tconst", "season", "episode", "fan_title"]].copy()
    for col in TAG_COLUMNS:
        sheet[col] = ""
    sheet["notes"] = ""
    sheet.to_csv(HC / "handcheck.csv", index=False)

    with open(HC / "handcheck_recaps.md", "w", encoding="utf-8") as f:
        f.write("# Hand-check recaps\n\nWhat each column means:\n\n")
        for col, meaning in TAG_COLUMNS.items():
            f.write(f"- `{col}`: {meaning}\n")
        for _, ep in chosen.iterrows():
            f.write(f"\n\n## S{ep['season']}E{ep['episode']:02d} {ep['fan_title']}\n\n")
            f.write(str(ep["recap"]).strip() + "\n")
            if isinstance(ep["resolution"], str) and ep["resolution"].strip():
                f.write("\n**Case resolution:** " + ep["resolution"].strip() + "\n")

    print(chosen.groupby("season").size().to_string())
    print(f"wrote handcheck.csv and handcheck_recaps.md ({N} episodes)")


if __name__ == "__main__":
    main()
