"""Apply Prabhav's rulings on the disagreements to make the final hand-check labels.

    python apply_rulings.py
    python compare_handcheck.py handcheck_final.csv

In disagreements.csv, fill the `ruling` column of every row with one of:
    claude   Claude's blind label was right
    qwen     the tagger was right
    or the correct value itself (yes / no; for H6a_rural: yes or no)
Every row must be ruled. Cells where Claude and the tagger agreed keep Claude's label, unless you
overrule them by adding a row to disagreements.csv yourself (Amendment 4 item 2).
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]   # repo root (scripts live one folder down)
HC = ROOT / "handcheck"


def main():
    labels = pd.read_csv(HC / "handcheck_claude.csv")
    rulings = pd.read_csv(HC / "disagreements.csv", dtype=str).fillna("")
    # rulings.csv comes from rulings_quiz.html: one row per disagreements.csv row, in order.
    if (HC / "rulings.csv").exists():
        quiz = pd.read_csv(HC / "rulings.csv", dtype=str).fillna("")
        assert len(quiz) == len(rulings) and list(quiz["row"].astype(int)) == list(range(len(rulings)))
        rulings["ruling"] = quiz["ruling"]
        rulings.to_csv(HC / "disagreements.csv", index=False)
    missing = rulings[rulings["ruling"].str.strip() == ""]
    if len(missing):
        raise SystemExit(f"{len(missing)} rows of disagreements.csv have no ruling yet")

    for _, r in rulings.iterrows():
        ruling = r["ruling"].strip().lower()
        value = {"claude": r["reference"], "qwen": r["tagger"]}.get(ruling, ruling)
        row = (labels["season"] == int(r["season"])) & (labels["episode"] == int(r["episode"]))
        assert row.sum() == 1, (r["season"], r["episode"])
        if r["tag"] == "H6a_rural":
            # the sheet stores the setting; only rural vs not-rural matters for the tag
            current = labels.loc[row, "H6a_setting"].iloc[0]
            if value == "yes":
                labels.loc[row, "H6a_setting"] = "rural"
            elif current == "rural":
                labels.loc[row, "H6a_setting"] = "not rural"
        else:
            labels.loc[row, r["tag"]] = value

    labels.to_csv(HC / "handcheck_final.csv", index=False)
    print(f"applied {len(rulings)} rulings -> handcheck_final.csv")


if __name__ == "__main__":
    main()
