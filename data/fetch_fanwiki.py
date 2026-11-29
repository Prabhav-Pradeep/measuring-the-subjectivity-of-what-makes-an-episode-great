"""Fetch episode recaps from the Mentalist fan wiki (thementalist.fandom.com) for all 151 episodes.

Why all 151 and not just the thin Wikipedia summaries: if only some episodes got long fan recaps,
those episodes would get more tags simply because there is more text, which is a bias. One source
for every episode keeps tagging conditions equal.

For each episode in episodes.csv:
  1. try the page under the IMDb title, then the Wikipedia title, then the wiki's search;
  2. accept a page only if its infobox says the same season AND episode number;
  3. keep only the plot sections ("Recap" and "Case Resolution", or similar), as plain text.
Cast lists, quotes, trivia, images and anything else are dropped, so nothing rating-like is kept.

Writes fanwiki.csv: tconst, season, episode, fan_title, recap, resolution, recap_words,
resolution_words, source_url, status. source_url pins the exact page revision.
Fan wiki text is CC BY-SA, so the write-up must credit the source.
"""
import re
import time

import pandas as pd
import requests
from bs4 import BeautifulSoup
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]   # repo root (scripts live one folder down)

API = "https://thementalist.fandom.com/api.php"
HEADERS = {"User-Agent": "episode-summary-research-script/0.1"}
RECAP_NAMES = ("recap", "synopsis", "plot", "summary")
RESOLUTION_NAMES = ("case resolution",)


def get(params):
    params = {**params, "format": "json", "formatversion": 2}
    for attempt in range(3):
        try:
            resp = requests.get(API, params=params, headers=HEADERS, timeout=30)
            resp.raise_for_status()
            return resp.json()
        except requests.RequestException:
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"failed after retries: {params}")


def parse_page(title):
    """Return the parsed page (html, wikitext, revid, title) or None if it doesn't exist."""
    data = get({"action": "parse", "page": title, "prop": "text|wikitext|revid", "redirects": 1})
    return data.get("parse")


def infobox_numbers(wikitext):
    # some pages write "season=4", others "season = [[Season 4|season four]]"
    season = re.search(r"\|\s*season\s*=\s*(?:\[\[\s*season\s*)?(\d+)", wikitext, re.I)
    # two-part episodes can share one page: "episode = 23 + 24"
    episode = re.search(r"\|\s*episode\s*=\s*([\d\s+&,and]+)", wikitext, re.I)
    numbers = {int(n) for n in re.findall(r"\d+", episode.group(1))} if episode else set()
    return (int(season.group(1)) if season else None), numbers


def section_text(html, names):
    """Plain text of every h2 section whose heading starts with one of `names`."""
    soup = BeautifulSoup(html, "html.parser")
    for junk in soup.select("figure, .thumb, .reference, sup, .mw-editsection, table, .toc"):
        junk.decompose()
    parts = []
    for h2 in soup.find_all("h2"):
        heading = h2.get_text(" ", strip=True).lower()
        if not heading.startswith(names):
            continue
        for sib in h2.find_next_siblings():
            if sib.name == "h2":
                break
            parts.append(sib.get_text(" ", strip=True))
    return " ".join(" ".join(parts).split())


def candidate_titles(row):
    titles = [row["imdb_title"], row["wiki_title"]]
    hits = get({"action": "query", "list": "search", "srsearch": row["imdb_title"], "srlimit": 5})
    titles += [h["title"] for h in hits["query"]["search"]]
    seen, out = set(), []
    for t in titles:
        if isinstance(t, str) and t not in seen:
            seen.add(t)
            out.append(t)
    return out


def find_episode(row):
    for title in candidate_titles(row):
        page = parse_page(title)
        time.sleep(0.5)
        if page:
            season, numbers = infobox_numbers(page["wikitext"])
            if season == row["season"] and row["episode"] in numbers:
                return page
    return None


def main():
    episodes = pd.read_csv(ROOT / "data" / "summaries.csv")[["tconst", "season", "episode", "imdb_title", "wiki_title"]]
    out = []
    for _, row in episodes.iterrows():
        page = find_episode(row)
        if page is None:
            out.append({"tconst": row["tconst"], "season": row["season"], "episode": row["episode"],
                        "status": "not found"})
            print(f"S{row['season']}E{row['episode']:02d} NOT FOUND ({row['imdb_title']})")
            continue
        recap = section_text(page["text"], RECAP_NAMES)
        resolution = section_text(page["text"], RESOLUTION_NAMES)
        out.append({
            "tconst": row["tconst"], "season": row["season"], "episode": row["episode"],
            "fan_title": page["title"], "recap": recap, "resolution": resolution,
            "recap_words": len(recap.split()), "resolution_words": len(resolution.split()),
            "source_url": f"https://thementalist.fandom.com/index.php?oldid={page['revid']}",
            "status": "ok" if recap else "no recap section",
        })
        print(f"S{row['season']}E{row['episode']:02d} {page['title']}: {len(recap.split())} + "
              f"{len(resolution.split())} words")

    df = pd.DataFrame(out)
    assert len(df) == 151, "episode count changed"
    print("\nstatus counts:\n", df["status"].value_counts().to_string())
    print("\nrecap words by season (median):\n", df.groupby("season")["recap_words"].median().to_string())
    print("\nrecap words: ", df["recap_words"].describe()[["min", "50%", "max"]].to_dict())
    df.to_csv(ROOT / "data" / "fanwiki.csv", index=False)
    print("wrote fanwiki.csv")


if __name__ == "__main__":
    main()
