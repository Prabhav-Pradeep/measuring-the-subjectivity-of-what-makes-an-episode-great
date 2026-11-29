"""Turn the tagger's raw answers into the H1-H9 tags (preregistration Amendment 2 item 3).

    python derive_tags.py

Reads  tags_raw_qwen2.5-14b_prompt-9f0d0e59.jsonl  (the frozen run) and  fanwiki.csv  (the recaps).
Writes tags.csv: one row per episode, in broadcast order, with every derived tag plus the raw
pieces they come from, and prints how many "yes" answers failed the quote check.

No ratings are read here.

Quote check (Amendment 3, 4d): lowercase, drop everything except letters and digits, then accept
the quote if at least 90% of it (by characters) appears as one unbroken run in the recap. A "yes"
whose quote fails, or has no quote, is turned into "no".
"""
import json
import math
import re
from collections import Counter

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]   # repo root (scripts live one folder down)

RAW = ROOT / "tagging" / "tags_raw_qwen2.5-14b_prompt-9f0d0e59.jsonl"
MAIN = {"Jane", "Lisbon", "Cho", "Rigsby", "Van Pelt", "Abbott", "Fischer", "Wylie"}
NOTHING = {"", "none", "null", "no", "n/a", "na", "unknown"}


def squash(text):
    return re.sub(r"[^a-z0-9]", "", str(text).lower())


def quote_ok(quote, recap_squashed):
    q = squash(quote)
    if not q:
        return False
    k = math.ceil(0.9 * len(q))
    # Any unbroken run of k characters from the quote that appears in the recap.
    return any(q[i:i + k] in recap_squashed for i in range(len(q) - k + 1))


def is_yes(value):
    return str(value).strip().lower() == "yes"


def main():
    eps = pd.read_csv(ROOT / "data" / "fanwiki.csv")
    eps["text"] = (eps["recap"].fillna("") + " " + eps["resolution"].fillna("")).str.strip()
    eps = eps.sort_values(["season", "episode"]).reset_index(drop=True)
    raw = {}
    for line in open(RAW, encoding="utf-8"):
        r = json.loads(line)
        raw[r["tconst"]] = r["tags"]
    assert set(raw) == set(eps["tconst"]), "raw file doesn't cover exactly the 151 episodes"

    failed = Counter()      # quote-check failures among "yes" answers, per field
    yes_before = Counter()  # "yes" answers before the quote check, per field
    rows, seen_worlds, con_names = [], set(), []

    for _, ep in eps.iterrows():
        t = raw[ep["tconst"]]
        recap = squash(ep["text"])

        def checked(field, answer_is_yes):
            """A yes/no field after the quote check."""
            if not answer_is_yes:
                return 0
            yes_before[field] += 1
            if quote_ok(t[field].get("quote", ""), recap):
                return 1
            failed[field] += 1
            return 0

        motive = checked("motive_domestic", is_yes(t["motive_domestic"]["answer"]))
        suburban = checked("suburban_family", is_yes(t["suburban_family"]["answer"]))
        pl = t["personal_life"]
        personal = checked("personal_life", is_yes(pl["answer"]) and pl.get("whose") in MAIN)
        # Amendment 5: the era is a fact of the show's timeline (the team works for the FBI from
        # S6E09, after the time jump), so it is set from season/episode, not from the tagger,
        # which got it wrong on 18 episodes. The tagger's answer is kept as fbi_era_tagger.
        fbi_era_tagger = int(is_yes(t["fbi_era"]["answer"]))
        fbi_era = int(ep["season"] == 7 or (ep["season"] == 6 and ep["episode"] >= 9))
        fbi = checked("fbi_involved", is_yes(t["fbi_involved"]["answer"]))
        returning = checked("returning", is_yes(t["returning"]["answer"]))
        red_john = checked("red_john", is_yes(t["red_john"]["answer"]))

        setting = str(t["setting"]["answer"]).strip().lower()
        if setting != "unclear" and not quote_ok(t["setting"].get("quote", ""), recap):
            failed["setting"] += 1
            setting = "unclear"

        world = str(t["world"]["answer"]).strip().lower()
        if world in NOTHING:
            world = "none"
        else:
            yes_before["world"] += 1
            if not quote_ok(t["world"].get("quote", ""), recap):
                failed["world"] += 1
                world = "none"
        if world == "none":
            h6b = "none"
        else:
            h6b = "world_repeat" if world in seen_worlds else "world_first"
            seen_worlds.add(world)

        killer = squash(t.get("killer", ""))
        excons = []
        for p in t["ex_cons"]:
            if not is_yes(p.get("qualifies")):
                continue
            yes_before["ex_cons"] += 1
            if quote_ok(p.get("quote", ""), recap):
                excons.append(p["name"])
            else:
                failed["ex_cons"] += 1
        not_killer = [n for n in excons if not killer or squash(n) not in killer and killer not in squash(n)]

        girl = checked("young_girl", is_yes(t["young_girl"]["answer"]))
        jane_girl = int(girl and is_yes(t["jane_interacts"]["answer"]))

        cons = []
        for p in t["cons"]:
            if not is_yes(p.get("qualifies")):
                continue
            yes_before["cons"] += 1
            if quote_ok(p.get("quote", ""), recap):
                cons.append(p["name"])
            else:
                failed["cons"] += 1
        con_names.append(cons)

        rows.append({
            "tconst": ep["tconst"], "season": ep["season"], "episode": ep["episode"],
            "title": ep["fan_title"], "recap_words": len(str(ep["text"]).split()),
            "H1": int(motive or suburban), "motive_domestic": motive, "suburban_family": suburban,
            "H2": personal, "personal_who": pl.get("who", "") if personal else "",
            "fbi_era": fbi_era, "fbi_involved": fbi, "H3": 0 if fbi_era else fbi,
            "fbi_era_tagger": fbi_era_tagger, "H3_tagger_era": 0 if fbi_era_tagger else fbi,
            "H4": int(returning or red_john), "returning": returning, "red_john": red_john,
            "setting": setting, "H6a": int(setting == "rural"),
            "world": world, "H6b": h6b,
            "H7": int(bool(excons)), "H7b": int(bool(not_killer)), "ex_cons": "; ".join(excons),
            "killer": t.get("killer", ""),
            "H8": girl, "H8b": jane_girl,
            "H9": int(bool(cons)), "cons": "; ".join(cons),
        })

    # H9b: the con characters appear in no other episode's con list (matched on any name word of
    # 4+ letters, so "Bret Stiles" and "Stiles" count as the same person).
    def words(name):
        return {w for w in re.findall(r"[a-z]+", name.lower()) if len(w) >= 4}
    for i, row in enumerate(rows):
        others = set().union(*(words(n) for j, c in enumerate(con_names) if j != i for n in c))
        row["H9b"] = int(row["H9"] and not any(words(n) & others for n in con_names[i]))

    out = pd.DataFrame(rows)
    out.to_csv(ROOT / "data" / "tags.csv", index=False)

    print(f"wrote tags.csv ({len(out)} episodes)\n")
    print("quote check: 'yes' answers that failed and were set to 'no'")
    for field in sorted(yes_before):
        print(f"  {field:16s} {failed[field]:3d} of {yes_before[field]:3d}")
    if failed["setting"]:
        print(f"  setting           {failed['setting']:3d} non-unclear answers set to unclear")
    print()
    tag_cols = ["H1", "H2", "H3", "H4", "H6a", "H7", "H7b", "H8", "H8b", "H9", "H9b", "fbi_era"]
    print("tagged episodes (count of 1s):")
    print(out[tag_cols].sum().to_string())
    print("\nH6b:", out["H6b"].value_counts().to_dict())


if __name__ == "__main__":
    main()
