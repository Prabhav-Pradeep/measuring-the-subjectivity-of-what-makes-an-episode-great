"""Send each episode's fan-wiki recap to a local Ollama model with tagging_prompt.md; save the answers.

    python tag_episodes.py --pilot practice   # the 5 season 3-4 episodes the prompt was tuned on
    python tag_episodes.py --pilot check      # 5 other season 3-4 episodes, to judge fresh
    python tag_episodes.py --episodes S4E03   # hand-picked season 3-4 episodes (targeted checks)
    python tag_episodes.py                    # all 151 episodes
    python tag_episodes.py --model llama3.2   # a different Ollama model (default qwen2.5:14b)

Needs the Ollama app running (it serves http://localhost:11434) and the model pulled.

Output: tags_raw_<model>_prompt-<id>.jsonl, where <id> fingerprints the prompt text, so answers
from different models or prompt versions never mix. One JSON object per line: the episode's tconst, the model's answers
exactly as returned, the model name and digest (exact version), and timing. Episodes already in
the file are skipped, so a stopped run can simply be restarted.

This script only collects the LLM's factual answers. Turning them into H1-H9 (and checking the
quotes against the recap) is a separate step, as Amendment 2 of the preregistration says.

The model never sees the title, season, episode number or any rating: only the recap.
"""
import argparse
import hashlib
import json
import random
import re
import time
from pathlib import Path

import pandas as pd
import requests

OLLAMA = "http://localhost:11434"
DEFAULT_MODEL = "qwen2.5:14b"
HERE = Path(__file__).resolve().parent
FANWIKI = HERE / "fanwiki.csv" if (HERE / "fanwiki.csv").exists() else HERE.parent / "data" / "fanwiki.csv"
PROMPT = (HERE / "tagging_prompt.md").read_text(encoding="utf-8")
# Short fingerprint of the prompt text. It goes into the output file name, so answers from
# different prompt versions can never end up mixed in one file.
PROMPT_ID = hashlib.sha1(PROMPT.encode("utf-8")).hexdigest()[:8]

# Prompt development uses season 3-4 episodes only (the source set, never the test set):
#   practice: the 5 episodes prompt v1 was tuned on (the first pilot)
#   check:    5 more, used to judge prompt v2 (and then to tune v3, so no longer fresh)
#   check2:   5 more, used to judge prompt v3 (and then to tune v4)
#   check3:   5 more, never used for tuning, to judge prompt v4 fresh
# Each set is drawn from the season 3-4 episodes not already in an earlier set.
PILOT_SETS = {"practice": 7, "check": 8, "check2": 9, "check3": 10}

# Ollama's default context window is short and it silently drops whatever doesn't fit.
# The longest recap is ~5,000 tokens and the prompt ~1,300, so leave plenty of room.
NUM_CTX = 12288
# A normal answer is ~1,000 tokens. Small models sometimes loop under a forced JSON format
# (llama3.2 3B wrote 7,500+ tokens on one episode), so cap the answer; a capped answer is an error.
NUM_PREDICT = 3000
OPTIONS = {"temperature": 0, "seed": 42, "num_ctx": NUM_CTX, "num_predict": NUM_PREDICT}

YES_NO = {"type": "string", "enum": ["yes", "no"]}


MAIN_CHARACTERS = ["Jane", "Lisbon", "Cho", "Rigsby", "Van Pelt", "Abbott", "Fischer", "Wylie"]
FIELD_SCHEMAS = {"whose": {"type": "string", "enum": MAIN_CHARACTERS + ["none"]}}


def answer(extra=None, answer_schema=YES_NO):
    """Schema for {"quote", "reason", extra fields..., "answer"}.
    The order matters: the model writes fields in this order, so it copies the evidence and
    states a reason BEFORE committing to an answer (a small model answers better that way)."""
    props = {"quote": {"type": "string"}, "reason": {"type": "string"}}
    for field in extra or []:
        props[field] = FIELD_SCHEMAS.get(field, {"type": "string"})
    props["answer"] = answer_schema
    return {"type": "object", "properties": props, "required": list(props)}


def person_list(kind_field, kinds, extra=None):
    """A list of candidates. Each ends with "qualifies": the model's verdict on that candidate.
    Without it (prompt v2) the model listed people even when its own reason rejected them."""
    props = {"name": {"type": "string"}, "quote": {"type": "string"}, "reason": {"type": "string"}}
    for field in extra or []:
        props[field] = {"type": "string"}
    props[kind_field] = {"type": "string", "enum": kinds}
    props["qualifies"] = YES_NO
    return {"type": "array", "items": {"type": "object", "properties": props, "required": list(props)}}


# Mirrors the "Answer format" section of tagging_prompt.md; Ollama forces the reply to match it.
# "world" and "killer" are plain strings: "none" / "null" / "" are read as "no" in the next step.
SCHEMA = {
    "type": "object",
    "properties": {
        "motive_domestic": answer(),
        "suburban_family": answer(),
        # "whose" must be one of the main characters (or "none"): prompt v3 counted the relatives
        # of non-main characters (e.g. Hightower's cousin) and main characters themselves.
        "personal_life": answer(["who", "whose", "relation"]),
        "fbi_era": answer(),
        "fbi_involved": answer(),
        "returning": answer(["what"]),
        "red_john": answer(),
        "setting": answer(answer_schema={"type": "string", "enum": ["rural", "suburban", "urban", "unclear"]}),
        "world": answer(answer_schema={"type": "string"}),
        "ex_cons": person_list("role", ["victim", "suspect", "family"]),
        "killer": {"type": "string"},
        "young_girl": answer(["who"]),
        "jane_interacts": answer(),
        "cons": person_list("type", ["psychic", "cult", "grifter"], extra=["how_they_deceive"]),
    },
}
SCHEMA["required"] = list(SCHEMA["properties"])


def model_digest(model):
    full = model if ":" in model else f"{model}:latest"
    for m in requests.get(f"{OLLAMA}/api/tags", timeout=30).json()["models"]:
        if m["name"] == full:
            return m["digest"]
    raise SystemExit(f"model {model} not found in Ollama; run: ollama pull {model}")


def tag(model, recap):
    body = {
        "model": model,
        "messages": [{"role": "user", "content": PROMPT.replace("{recap}", recap)}],
        "format": SCHEMA,
        "options": OPTIONS,
        "stream": False,
    }
    resp = requests.post(f"{OLLAMA}/api/chat", json=body, timeout=3600)
    resp.raise_for_status()
    data = resp.json()
    # If the prompt filled the whole window, part of the recap was cut off: stop rather than tag it.
    if data.get("prompt_eval_count", 0) >= NUM_CTX - 64:
        raise RuntimeError(f"input may have been truncated ({data['prompt_eval_count']} tokens)")
    if data.get("done_reason") == "length":
        raise RuntimeError(f"answer hit the {NUM_PREDICT}-token cap (the model probably looped)")
    return json.loads(data["message"]["content"]), data


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", choices=list(PILOT_SETS) + ["all"],
                        help="tag one 5-episode season 3-4 pilot set, or all of them")
    parser.add_argument("--episodes", nargs="+", metavar="SxxEyy",
                        help="tag hand-picked season 3-4 episodes, e.g. --episodes S4E03 S3E07")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Ollama model name")
    args = parser.parse_args()
    model_name = args.model.replace(":", "-").replace("/", "-")
    out = HERE / (f"tags_raw_{model_name}_prompt-{PROMPT_ID}.jsonl")
    print(f"prompt {PROMPT_ID} -> {out}", flush=True)

    eps = pd.read_csv(FANWIKI)
    eps["text"] = (eps["recap"].fillna("") + " " + eps["resolution"].fillna("")).str.strip()
    if args.episodes:
        wanted = []
        for code in args.episodes:
            m = re.fullmatch(r"S(\d+)E(\d+)", code.upper())
            if not m:
                raise SystemExit(f"{code}: write episodes like S4E03")
            season, number = int(m.group(1)), int(m.group(2))
            # Prompt development may only look at the source set; test-set tags come from the
            # final prompt in one full run, never from hand-picked checks.
            if season not in (3, 4):
                raise SystemExit(f"{code}: only season 3-4 episodes can be hand-picked (S1,2,5,6,7 are the test set)")
            wanted.append((season, number))
        eps = eps[[(s, e) in wanted for s, e in zip(eps["season"], eps["episode"])]]
    elif args.pilot:
        source = eps[eps["season"].isin([3, 4])]
        used = []
        for name, seed in PILOT_SETS.items():       # sets are drawn in order, without overlap
            rest = [i for i in source.index if i not in used]
            chosen = random.Random(seed).sample(rest, 5)
            if name == args.pilot:
                eps = source.loc[chosen]
                break
            used += chosen
        if args.pilot == "all":
            eps = source.loc[used]

    done = set()
    if out.exists():
        done = {json.loads(line)["tconst"] for line in out.read_text(encoding="utf-8").splitlines()}

    digest = model_digest(args.model)
    for _, ep in eps.iterrows():
        if ep["tconst"] in done:
            continue
        start = time.time()
        tags, data = tag(args.model, ep["text"])
        seconds = round(time.time() - start)
        record = {"tconst": ep["tconst"], "model": args.model, "digest": digest,
                  "prompt_id": PROMPT_ID, "options": OPTIONS,
                  "tags": tags, "prompt_tokens": data.get("prompt_eval_count"),
                  "output_tokens": data.get("eval_count"), "seconds": seconds}
        with out.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        print(f"S{ep['season']}E{ep['episode']:02d} {ep['fan_title']}: done in {seconds}s "
              f"({data.get('prompt_eval_count')} prompt tokens)", flush=True)


if __name__ == "__main__":
    main()
