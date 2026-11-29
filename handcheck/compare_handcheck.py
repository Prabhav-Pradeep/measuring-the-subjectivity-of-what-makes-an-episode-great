"""Compare the tagger's derived tags (tags.csv) with the hand-check labels (Amendment 4).

    python compare_handcheck.py                       # tagger vs Claude's blind labels
    python compare_handcheck.py handcheck_final.csv   # tagger vs the final labels, after Prabhav rules

Writes disagreements.csv (one row per disagreeing cell, with the tagger's evidence) and prints
agreement per tag. The "unreliable" rule is Amendment 4 item 3.
"""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]   # repo root (scripts live one folder down)
HC = ROOT / "handcheck"

REFERENCE = sys.argv[1] if len(sys.argv) > 1 else "handcheck_claude.csv"

# sheet column -> how to read the same thing from tags.csv
COLUMNS = {
    "H1_motive_domestic": lambda r: "yes" if r["motive_domestic"] else "no",
    "H1_suburban_family": lambda r: "yes" if r["suburban_family"] else "no",
    "H1_combined": lambda r: "yes" if r["H1"] else "no",
    "H2_personal_life": lambda r: "yes" if r["H2"] else "no",
    "H3_fbi_involved": lambda r: "na" if r["fbi_era"] else ("yes" if r["fbi_involved"] else "no"),
    "H4_returning": lambda r: "yes" if r["returning"] else "no",
    "H4_red_john": lambda r: "yes" if r["red_john"] else "no",
    "H4_combined": lambda r: "yes" if r["H4"] else "no",
    "H6a_rural": lambda r: "yes" if r["setting"] == "rural" else "no",
    "H6a_setting": lambda r: r["setting"],     # 4-way, information only (not a tag)
    "H6b_world": lambda r: "none" if r["world"] == "none" else "yes",
    "H7_criminal_past": lambda r: "yes" if r["H7"] else "no",
    "H8_young_girl": lambda r: "yes" if r["H8"] else "no",
    "H8b_jane_interacts": lambda r: "yes" if r["H8b"] else "no",
    "H9_rival_con": lambda r: "yes" if r["H9"] else "no",
}
# which raw field holds the tagger's evidence for each column
EVIDENCE = {
    "H1_motive_domestic": "motive_domestic", "H1_suburban_family": "suburban_family",
    "H2_personal_life": "personal_life", "H1_combined": "motive_domestic", "H4_combined": "returning", "H3_fbi_involved": "fbi_involved",
    "H4_returning": "returning", "H4_red_john": "red_john", "H6a_setting": "setting", "H6a_rural": "setting",
    "H6b_world": "world", "H7_criminal_past": "ex_cons", "H8_young_girl": "young_girl",
    "H8b_jane_interacts": "jane_interacts", "H9_rival_con": "cons",
}


def norm(value, column):
    v = str(value).strip().lower()
    if column == "H6a_rural" and v not in ("yes", "no"):     # reading the reference's setting
        return "yes" if v == "rural" else "no"
    if column == "H6b_world":
        return "none" if v in ("", "none", "nan") else "yes"
    return v


def main():
    ref = pd.read_csv(HC / Path(REFERENCE).name)
    tags = pd.read_csv(ROOT / "data" / "tags.csv").fillna("")
    raw = {}
    for line in open(ROOT / "tagging" / "tags_raw_qwen2.5-14b_prompt-9f0d0e59.jsonl", encoding="utf-8"):
        r = json.loads(line)
        raw[(r["tconst"])] = r["tags"]
    # the combined tags the regression uses: H1 = motive OR suburban; H4 = returning OR Red John
    ref["H1_combined"] = ["yes" if "yes" in (str(a).lower(), str(b).lower()) else "no"
                          for a, b in zip(ref["H1_motive_domestic"], ref["H1_suburban_family"])]
    ref["H4_combined"] = ["yes" if "yes" in (str(a).lower(), str(b).lower()) else "no"
                          for a, b in zip(ref["H4_returning"], ref["H4_red_john"])]
    merged = ref.merge(tags, on=["season", "episode"], how="left", validate="one_to_one")
    assert merged["tconst"].notna().all()

    disagreements, summary = [], []
    for col, read in COLUMNS.items():
        agree = total = ref_yes = tagger_yes = both_yes = 0
        for _, r in merged.iterrows():
            truth = norm(r["H6a_setting"] if col == "H6a_rural" else r[col], col)
            if truth == "na":
                continue
            mine = norm(read(r), col)
            total += 1
            agree += truth == mine
            if col != "H6a_setting":
                ref_yes += truth == "yes"
                tagger_yes += mine == "yes"
                both_yes += truth == mine == "yes"
            if truth != mine and col not in ("H6a_setting", "H1_combined", "H4_combined"):
                field = EVIDENCE[col]
                ev = raw[r["tconst"]][field]
                if isinstance(ev, list):
                    ev = [{k: p.get(k) for k in ("name", "quote", "qualifies")} for p in ev]
                disagreements.append({
                    "season": r["season"], "episode": r["episode"], "title": r["title"],
                    "tag": col, "reference": truth, "tagger": mine,
                    "tagger_evidence": json.dumps(ev, ensure_ascii=False)[:600],
                    "reference_notes": r.get("notes", ""), "ruling": "",
                })
        pct = agree / total
        found = both_yes / ref_yes if ref_yes else None
        right = both_yes / tagger_yes if tagger_yes else None
        if col == "H6a_setting":     # not a tag: report, but no reliability verdict
            summary.append({"tag": col + " (info)", "n": total, "agreement": f"{pct:.0%}"})
            continue
        unreliable = pct < 0.8 or (ref_yes >= 3 and (found < 0.5 or (right is not None and right < 0.5)))
        summary.append({"tag": col, "n": total, "agreement": f"{pct:.0%}",
                        "ref_yes": ref_yes, "tagger_yes": tagger_yes,
                        "found": "" if found is None else f"{found:.0%}",
                        "right": "" if right is None else f"{right:.0%}",
                        "unreliable": "UNRELIABLE" if unreliable else ""})

    out = "disagreements.csv" if Path(REFERENCE).name == "handcheck_claude.csv" else "disagreements_after_rulings.csv"
    if out == "disagreements.csv" and (HC / out).exists() and (pd.read_csv(HC / out, dtype=str)["ruling"].fillna("") != "").any():
        raise SystemExit("disagreements.csv already holds rulings; not overwriting it")
    pd.DataFrame(disagreements).to_csv(HC / out, index=False)
    print(f"reference: {REFERENCE}\n")
    print(pd.DataFrame(summary).to_string(index=False))
    print(f"\n{len(disagreements)} disagreeing cells -> {out}")
    print("found = share of the reference's yes cases the tagger also said yes to;"
          " right = share of the tagger's yes answers that the reference agrees with")


if __name__ == "__main__":
    main()
