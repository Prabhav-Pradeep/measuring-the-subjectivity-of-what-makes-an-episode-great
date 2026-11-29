"""Fetch a plot summary for every Mentalist episode from Wikipedia's season pages.

Reads episodes.csv (from build_episode_list.py) and writes summaries.csv with one row per episode:
tconst, season, episode, imdb_title, wiki_title, title_match, summary, words, source_url.

Episodes are matched on (season, number in season), not on title, because IMDb and Wikipedia
sometimes spell titles differently. Rows where the titles disagree are flagged for a manual look.
source_url pins the exact Wikipedia revision used, so the summaries can be re-fetched identically.

Only the summary text is kept. The pages also list U.S. viewer numbers, which are a popularity
signal, so they are deliberately not saved (the tagger must not see anything rating-like).
"""
import re
import time

import pandas as pd
import requests
from bs4 import BeautifulSoup
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]   # repo root (scripts live one folder down)

API = "https://en.wikipedia.org/w/api.php"
HEADERS = {"User-Agent": "episode-summary-research-script/0.1"}


def fetch_season(season):
    """Return (rows, revision_url) for one season page. rows = list of (number_in_season, title, summary)."""
    params = {
        "action": "parse",
        "page": f"The Mentalist (season {season})",
        "prop": "text|revid",
        "redirects": 1,
        "format": "json",
        "formatversion": 2,
    }
    resp = requests.get(API, params=params, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    page = resp.json()["parse"]
    url = f"https://en.wikipedia.org/w/index.php?oldid={page['revid']}"

    table = BeautifulSoup(page["text"], "html.parser").find("table", class_="wikiepisodetable")
    rows = []
    for tr in table.find_all("tr", class_="vevent"):
        cells = tr.find_all("td")
        number = int(re.sub(r"\D", "", cells[0].get_text()))          # "No. in season"
        title = tr.find("td", class_="summary").get_text(strip=True).strip('"')
        desc_row = tr.find_next_sibling("tr")
        summary = ""
        if desc_row is not None and "expand-child" in (desc_row.get("class") or []):
            for sup in desc_row.find_all("sup"):                          # drop [1]-style citations
                sup.decompose()
            summary = " ".join(desc_row.get_text(" ", strip=True).split())
        rows.append((number, title, summary))
    return rows, url


def normalise(title):
    return re.sub(r"[^a-z0-9]", "", title.lower())


def main():
    episodes = pd.read_csv(ROOT / "data" / "episodes.csv")
    wiki = []
    for season in sorted(episodes["seasonNumber"].unique()):
        rows, url = fetch_season(season)
        print(f"season {season}: {len(rows)} episodes on Wikipedia")
        for number, title, summary in rows:
            wiki.append({"seasonNumber": season, "episodeNumber": number,
                         "wiki_title": title, "summary": summary, "source_url": url})
        time.sleep(1)                                                     # be polite to Wikipedia

    out = episodes.merge(pd.DataFrame(wiki), on=["seasonNumber", "episodeNumber"], how="left")
    out = out.rename(columns={"seasonNumber": "season", "episodeNumber": "episode",
                              "primaryTitle": "imdb_title"})
    out["title_match"] = [normalise(a) == normalise(b) if isinstance(b, str) else False
                          for a, b in zip(out["imdb_title"], out["wiki_title"])]
    out["words"] = out["summary"].fillna("").str.split().str.len()
    out = out[["tconst", "season", "episode", "imdb_title", "wiki_title", "title_match",
               "summary", "words", "source_url"]]

    assert len(out) == 151, "episode count changed"
    missing = out["summary"].isna() | (out["words"] == 0)
    print(f"\nmissing summaries: {missing.sum()}")
    print(f"title mismatches:  {(~out['title_match']).sum()}")
    print(out.loc[~out["title_match"], ["season", "episode", "imdb_title", "wiki_title"]].to_string(index=False))
    print(f"\nsummary length (words): {out['words'].describe()[['min', '50%', 'max']].to_dict()}")

    out.to_csv(ROOT / "data" / "summaries.csv", index=False)
    print("wrote summaries.csv")


if __name__ == "__main__":
    main()
