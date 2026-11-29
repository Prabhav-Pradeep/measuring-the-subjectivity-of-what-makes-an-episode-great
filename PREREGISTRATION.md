# Preregistration: What makes a Mentalist episode great?

**Author:** Prabhav Pradeep
**Status:** DRAFT. Not yet frozen. I saw some season 3–4 ratings while forming the hypotheses;
no other ratings have been looked at.

## 1. Question

I was binging the show "The Mentalist" after a hectic semester, and I couldn't help but notice, there was some kind of formula behind certain episodes that I liked very much, and the other viewers in IMDb also agree. 

So it got me to thinking "What makes a great Mentalist episode"

Then I decide to look for clues and patterns, and binged season 3 and 4 and here are the patterns I found:

**My main hunch (the one I'd bet on most):**

- **Rival con:** an episode is a certified banger when there's another "psychic" or con in the game:
  Bret Stiles, Kristina Frye, or some one-episode fake psychic trying to mislead the client (H9).

**Hunches I expect to make an episode better:**

- **Personal life:** someone from a main character's personal life shows up, like Lisbon's brother or Jane's imagined daughter (H2).
- **FBI:** the FBI is involved in the case (H3).
- **Returning case:** an old case, criminal or villain comes back, Red John included (H4).
- **Cho talks:** Cho gets a lot of dialogue (H5).
- **Rural:** the crime happens in a small town, on a farm or ranch, or somewhere remote (H6a).
- **New world:** the suspects all come from a specialised world the show hasn't done before, like an orchestra or a boxing gym (H6b).
- **Ex-con:** the victim, a suspect or a family member has done prison time (H7).
- **Young girl:** a little girl has a real role in the episode, because Jane sees his own daughter in her (H8).

**The hunch I expect to make an episode worse:**

- **Domestic murder:** an affair or spouse motive, or a suburban family killed at home (H1).

**Side questions** (reported, but not counted as findings):

- Does a specialised world still help the second time the show uses it? (H6b′)
- Is an ex-con better as a red herring, i.e. not the killer? (H7b)
- Does the returning-case effect hold up once Red John episodes are removed? (H4′)
- Does the young-girl effect get stronger when Jane interacts with her directly? (H8b)
- Does the rival-con effect hold for one-off cons only, without recurring characters like Bret or Kristina? (H9b)

The hypotheses come from seasons 3 and 4, but I will test them on the other seasons
(1, 2, 5, 6 and 7) to see what happens. The patterns were picked by watching seasons 3–4, so
those episodes can't fairly test them.


## 2. Outcome

Each episode's IMDb rating, converted to a **within-season z-score**:
(episode rating − season mean) / season SD.

Why within-season: we want to find what makes an episode good *compared to the episodes around it*.
If we don't normalize within each season, an episode from a good season looks better just because
the whole season was rated higher, and we can't tell if the episode itself is better or it's just a
season effect. So we compare each episode to its own season.

**Which episodes:**
- **Test set (confirmatory):** seasons 1, 2, 5, 6 and 7, about 103 episodes.
- **Source set (reported separately):** seasons 3 and 4, about 48 episodes, where the
  hypotheses came from. Results here are expected to look better and are not counted as evidence.
- The z-score is computed within each season, so the split does not change any episode's score.

## 3. Hypotheses

### Primary (tested alone at α = 0.05, no correction)

| # | Hypothesis | Expected direction |
|---|---|---|
| H9 | A rival con (fake psychic, cult leader or grifter) plays a real part | higher |

### Secondary (Holm-corrected across these 9)

| # | Hypothesis | Expected direction |
|---|---|---|
| H1 | Domestic murder: affair/spouse motive, or a suburban family killing | lower |
| H2 | A character from a main character's personal life appears | higher |
| H3 | The FBI is involved in the case | higher |
| H4 | A previous case or recurring antagonist returns (incl. Red John) | higher |
| H5 | Cho has substantial dialogue (only the 38 episodes with transcripts) | higher |
| H6a | Rural setting | higher |
| H6b | The suspects come from a specialised world the show hasn't used before | higher |
| H7 | An ex-con is among the victim, active suspects or family | higher |
| H8 | A girl under 12 has a real role in the episode | higher |

### Exploratory (reported, but not counted as findings)

| # | Hypothesis | Expected direction |
|---|---|---|
| H6b′ | The suspects come from a specialised world the show has used before | higher |
| H7b | The ex-con is a red herring (not the killer) | higher |
| H4′ | H4 rerun with Red John episodes removed | higher |
| H8b | Jane directly interacts with the girl | higher |
| H9b | H9 restricted to one-off cons (recurring cons excluded) | higher |

## 4. Tag definitions

Each tag is 0 or 1 unless stated otherwise.

- **H1, domestic murder:** 1 if **either** the motive involves an affair or a spouse/partner,
  **or** the victim is a member of a suburban family killed at or around home.
  Motive and setting are deliberately combined, so a significant H1 cannot say which one drives it.
- **H2, personal-life episode:** 1 if a character from a main character's personal life appears:
  family, someone from their past, or a love interest, whether real, imagined or a vision
  (e.g. Lisbon's brother, Jane's imagined daughter). The actor's fame does not matter.
  Characters who exist only for that week's case do not count.
- **H3, FBI:** 1 if FBI agents are actively working the case (on screen, investigating or taking
  over). A passing mention of the FBI does not count.
- **H4, returning case or antagonist:** 1 if a criminal, case or antagonist from an earlier
  episode appears or is central to the plot. Red John episodes count.
- **H5, Cho dialogue:** Cho's share of all spoken lines in the transcript, used as a number
  (not a 0/1 tag). The effect is reported per 10 percentage points of share.
  Speaker names must be cleaned first (the transcripts have typos such as "Libson").
- **H6a, rural:** 1 if the main crime location is a small town, a farm or ranch, or a remote area,
  not a city or suburb. An episode cannot be tagged both rural and suburban (H1).
- **H6b, specialised world:** the suspects form an ensemble from a specialised world with its
  own roles and jargon that a viewer wouldn't know from everyday life (e.g. an orchestra: the
  conductor, the oboist, the violinist). Ordinary workplaces (offices, law firms, family businesses)
  do not count. Coded as one of three values, tagged **in episode order** with a running list of
  worlds already used:
  - `none`: no specialised ensemble
  - `world_first`: a specialised world the show hasn't used before (tests H6b)
  - `world_repeat`: a specialised world the show has used before (tests H6b′)
- **H7, ex-con:** 1 if the victim, an active suspect, or a family member of the victim is stated
  to have served prison time. The killer counts.
- **H7b, red herring:** 1 if H7 = 1 and the ex-con is **not** the killer.
- **H8, young girl:** 1 if a girl roughly under 12 has a real role: a victim, a witness, the
  victim's daughter, or someone central to the case. Background extras do not count.
  Overlaps with H2 when Jane's imagined daughter appears; co-occurrence is reported after tagging.
  Summaries may leave children out, so this tag gets extra attention in the hand-check.
- **H8b, Jane and the girl:** 1 if H8 = 1 and Jane directly interacts with her on screen.
- **H9, rival con:** 1 if a character who deceives people **as a practice or profession** plays a
  real part in the episode: someone claiming psychic or supernatural powers, a cult leader, or a
  grifter/con artist. Recurring (e.g. Bret Stiles, Kristina Frye) and one-off characters both count.
  A killer who only lies to cover up the murder does not count.
- **H9b, one-off con:** 1 if H9 = 1 and the con character appears in no other episode.
  Separates "the con" from "a familiar recurring face" (which overlaps with H4 and sometimes H2).

## 5. Data sources

- **Ratings:** IMDb datasets (`title.episode`, `title.ratings`), all ~151 episodes
  (test set ~103, source set ~48).
- **H1–H4, H6a, H6b, H7, H8, H9:** episode plot summaries (Wikipedia episode lists). The source of
  every summary is recorded. *[Changed by Amendment 1: tags now come from fan-wiki recaps.]*
- **H5:** the 38 matched transcripts, using speaker labels. All 38 are from the test set
  (12 from S1, 20 from S2, 6 from S6).

## 6. Tagging procedure

1. An LLM tags each episode from its summary, with a one-line justification per tag.
2. Ratings are **not** in the file used for tagging.
3. H6b is tagged in episode order.
4. Prabhav hand-checks a random 30 episodes and reports agreement per tag. If agreement is poor,
   the prompt is fixed and the tagging is rerun (before ratings are seen).
5. The tags are frozen and committed **before** the ratings are joined.

## 7. Analysis plan

- **Confirmatory results use the test set only** (seasons 1, 2, 5, 6, 7).
- One regression: rating z ~ H1 + H2 + H3 + H4 + H6a + H6b(3 levels) + H7 + H8 + H9 + season fixed effects,
  with robust (HC3) standard errors. *[Amendment 1 adds log(recap words) as a control.]*
- Tags may overlap (an episode can have several). After tagging, a co-occurrence table is
  reported; if two tags almost always appear together, their effects are flagged as not separable.
- The same regression is run on the source set (seasons 3–4) and reported side by side, labelled
  as in-sample. If an effect is strong in S3–4 but vanishes in the test set, that's a sign the
  pattern was specific to the episodes I watched.
- H5 is tested in a separate model on the 38 transcript episodes, because adding it to the main
  model would cut that model to 38 episodes.
- One-sided tests in the stated directions.
- **Primary:** H9 at α = 0.05 with no correction.
- **Secondary:** Holm correction across the 9 secondary tests (H1–H8, with H6a and H6b separate).
- Report effect sizes (in z units) with 95% CIs, not just p-values.
- A rough power calculation: the smallest effect detectable with ~103 test episodes (and with 38 for H5).
- H4 is also reported with Red John episodes removed.
- **Note on season 7:** it has only ~13 episodes, so its within-season z-scores are noisier.

## 8. What would change my mind

I will drop a hunch if there isn't a strong relation between the tag and the ratings: say we
identify all the episodes with a rival con, but their average rating is not much higher than the
average of their season.

To make "not much higher" exact, the **smallest effect that matters is 0.3** (tagged episodes sit at
least 0.3 season-SDs above their season average; for H1, 0.3 below). For each hunch, using its
95% CI in the test set:

| Result | Verdict |
|---|---|
| CI entirely above 0 (and passes the correction for secondary hunches) | **Supported** |
| CI entirely below 0.3 | **Dropped**: any effect is too small to matter |
| CI includes both 0 and 0.3 | **Can't tell**: not enough episodes to decide |

For H5 (Cho, a number not a tag), "0.3" means 0.3 z per 10 percentage points of Cho's line share.

## Amendments

The original plan above is left as it was committed. Changes are listed here with their date and
reason, and the original sections point to them.

### Amendment 1 (2026-11-29): tagging source and a length control

**Made before any ratings were seen** apart from the season 3–4 ratings disclosed in the status line.
No tags exist yet.

**1. Tags come from fan-wiki recaps, not Wikipedia.**
- **What:** H1–H4, H6a, H6b, H7, H8 and H9 are tagged from the episode recaps on the Mentalist fan
  wiki (thementalist.fandom.com), for **all 151 episodes**. Only the plot sections ("Recap", and
  "Case Resolution" where it exists) are used, with no cast lists, trivia or quotes. Each page's
  exact revision is recorded (`fanwiki.csv`, made by `fetch_fanwiki.py`). The two-part season 3
  finale shares one page, so both parts get the same recap.
- **Why:** the Wikipedia summaries turned out to be too thin: 21 to 725 words, median 157, with 32
  episodes under 80 words. Many tags (ex-con, young girl, rival con) can't be seen in a two-line
  summary. The fan-wiki recaps run 337 to 3,875 words (median 1,383).
- **Why all 151 and not just the thin ones:** mixing sources would give some episodes much more
  text, and so more tags, than others. One source for every episode keeps tagging conditions equal.
- The Wikipedia summaries (`summaries.csv`) are kept for reference but are not used for tagging.

**2. Recap length is added as a control.**
- **What:** `log(recap words)` is added to the main regression. The results are also reported
  without it, as a check.
- **Why:** a longer recap gives more chances to spot a tag. And fans may write longer recaps for
  episodes they loved. Together, that could link tags to high ratings for a reason that has nothing
  to do with my hunches. Controlling for length removes that path.

**3. A check of the recap tags against transcripts.**
- **What:** the 38 episodes with transcripts are also tagged from their transcripts, and agreement
  with the recap tags is reported per tag. The transcript tags are not used in the main analysis.
- **Why:** this measures how much the recaps miss. If transcripts often find tags the recaps don't,
  that tag's result is less trustworthy, and the write-up says so.

**4. Where the ratings come from.**
- Ratings are joined from IMDb's `title.ratings` file by this study's own script, after the tags
  are frozen. The older project file `tv-script-critic/data/interim/fd_imdb_matched_v1.csv`
  contains Mentalist ratings, so it is not opened or used.

**Credit:** fan-wiki and Wikipedia text are licensed CC BY-SA; any write-up credits both sources.

### Amendment 2 (2026-11-29): tag clarifications and how the tagger works

**Made before any tagging and before any test-set ratings were seen.**

**1. H2 (personal life) clarified.** Personal life means family, friends, exes or love interests
whom a main character knew **before** the case, including visions or hallucinations of a main
character's family. It does **not** include criminals or adversaries the team met before (those are
H4 and H9), or work colleagues and bosses.
- **Why:** the original wording ("someone from their past") would have counted Red John and other
  recurring villains, overlapping heavily with H4 and H9.

**2. H3 (FBI) is tested on CBI-era episodes only.**
- **What:** from partway through season 6 the main team itself works for the FBI. The tagger reports
  `fbi_era` for every episode, and H3 is estimated only on episodes where `fbi_era` = no. In the
  main regression, H3 is set to 0 for FBI-era episodes and an `fbi_era` indicator is added, so H3's
  coefficient compares CBI-era episodes only.
- **Why:** in the FBI era, "the FBI is involved" is true of every episode, so the tag would only
  mark late seasons rather than test the hunch "the FBI stepping in makes a better episode".
- This reduces H3's effective sample; its power is reported separately.

**3. The tagger extracts facts; code applies the rules.** The LLM (prompt in `tagging_prompt.md`)
answers factual questions only. These tags are then computed in code, not by the LLM:
- **H1** = `motive_domestic` OR `suburban_family`.
- **H6a** = `setting` is `rural`.
- **H6b**: walking through episodes in broadcast order, `world_first` if the episode's `world` has
  not appeared in any earlier episode, `world_repeat` if it has, `none` if `world` is null.
- **H7** = at least one ex-con listed. **H7b** = at least one ex-con who is not the `killer`.
- **H8** = `young_girl`. **H8b** = `young_girl` AND `jane_interacts`.
- **H9** = at least one con listed. **H9b** = H9 and none of the episode's con characters appear in
  any other episode's con list.
- **H4′** = H4 rerun excluding episodes where `red_john` = yes.

**4. Evidence checks.**
- Every "yes" must come with a quote. Code checks that each quote appears word for word in the
  recap (ignoring case and spacing). A "yes" whose quote is not found is set to "no", and the
  number of such cases is reported.
- The tagger sees only the recap: no title, season, episode number or ratings. It is told to use
  only the recap, not any outside knowledge of the show.
- The hand-check of 30 random episodes (Section 6) compares Prabhav's own reading against these
  computed tags.

### Amendment 3 (2026-11-29): tagging model, prompt v2, and one rule change

**Made after a 5-episode pilot on season 3–4 episodes only, before any test-set tagging and before
any test-set ratings were seen.**

**1. Tagging model.** Tags come from `qwen2.5:14b` (Ollama, 4-bit), run on a Kaggle T4 GPU with
temperature 0, seed 42 and a 12,288-token context. The model's exact version (digest) and the
prompt's fingerprint are stored with every answer.
- **Why:** the laptop's only model, `llama3.2` (3B), ran on CPU, looped on the first episode
  (7,500+ tokens without finishing) and was abandoned.

**2. Prompt v2.** The first pilot (prompt v1, 5 episodes) showed the model saying "yes" far too
easily: personal life and rival con were "yes" in all 5 episodes, and about 13 of 19 "yes"
answers broke the written rules (e.g. Lisbon counted as "personal life", LaRoche as FBI, a TV host
as a psychic, current prisoners as ex-cons). Prompt v2 makes no change to what any hypothesis
means except item 3; it clarifies the rules the model broke:
- the model writes the quote and a one-line reason **before** each answer;
- "most episodes are 'no'; when in doubt, answer 'no'";
- named lists of main characters and of colleagues/bosses (Minelli, LaRoche, Hightower, Bertram,
  Bosco), and that they are CBI, not FBI;
- ex-con = served prison time **and was released**; current prisoners and criminal records alone
  don't count;
- rival con requires **deception** (fake powers, fake cures or treatments, scams); charisma, money
  or followers alone don't count; journalists and a killer's followers don't count;
- specialised-world examples added (a professional Santa association counts; a hospital, a
  prison, or the police don't);
- the setting quote must name or describe the place;
- an FBI agent appearing for personal reasons doesn't count as FBI involvement.

**3. H1 widened.** `suburban_family` now counts any victim from a suburban family, **however and
wherever** they were killed (previously: killed at or near home). H1 = `motive_domestic` OR
`suburban_family` as before.
- **Why:** in the pilot, a suburban father killed through a clinic's cover-up was the kind of
  episode the hunch is about, but didn't meet the "at home" rule. Decided from the episode's
  content, not from its rating.

**4. A check set before the full run.** The practice set (the 5 pilot episodes) was used to fix the
prompt, so it can't fairly test the fixed prompt. Prompt v2 is therefore also run on a **check
set** of 5 other season 3–4 episodes, which Prabhav judges before seeing any further prompt
changes. If prompt v2 still breaks the rules often on the check set, the prompt is revised again
(and recorded here) before the full run. The tags used in the analysis all come from one final
prompt version.

**4a. Prompt v3, after the check set.** On the check set, prompt v2 still listed a "rival con" in
all 5 episodes, all wrongly, and listed "ex-cons" its own reasons rejected (e.g. "does not
indicate that he served prison time", yet listed). Cause: list items had no yes/no verdict, so the
model listed every candidate it considered. Prompt v3:
- every candidate in the ex-con and rival-con lists ends with `qualifies: yes/no`; only "yes"
  counts (H7 = any qualifying ex-con; H9 = any qualifying con);
- rival-con candidates must state `how_they_deceive` before the verdict;
- Jane's own cons never count; a killer or suspect lying about a crime, or someone violent or
  tempted toward crime, is not a rival con (the model confused Jane conning a suspect with a con
  being on screen);
- people from the personal life of a non-main character (e.g. Minelli's date) don't count for H2.

Because the check set was then used to write v3, it is no longer a fair test. Prompt v3 is judged
on a **second check set** (`--pilot check2`: S4E15, S4E09, S3E24, S3E12, S3E16), never used for
tuning.

**4c. Prompt v4, after check2.** Prompt v3 got the rival con right in every episode where Prabhav
had a firm answer (including the hand-picked S4E03, Nate Glass), but H2 still counted people tied
to non-main characters (Hightower's cousin and ex) and a main character herself (Van Pelt), and
H7 counted a homeless man with no record. Prompt v4:
- `personal_life` names `whose` personal life it is, chosen from a fixed list of the 8 main
  characters or "none"; H2 = answer "yes" AND `whose` is a main character;
- "being poor, homeless or an addict is not a criminal past";
- rule calls made from the pilot, written into the prompt: salting a mine with planted gold is a
  rival con (Red Gold, Wes Attwood); living under a false identity to **hide** from a past crime is
  not a con, while using one to swindle people is (Blood and Sand, Gardner/Eddie Fish = not a
  con); a professional matchmaking agency is a specialised world (War of the Roses).
- Judged on a fresh **check3** set (S3E03, S4E19, S4E22, S3E01, S3E22), never used for tuning.

**4e. Last tuning step: model comparison, then freeze.** On check3, v4 fixed its targets (e.g.
"whose personal life") but new errors appeared, including rejecting cult leader Bret Stiles as a
rival con. The prompt had stopped improving, which points to the 14b model's limit. Final step,
fixed in advance:
- Prompt v5 = v4 plus one line restating the existing rule: "a cult leader always counts".
- A comparison of `qwen2.5:14b` against `qwen2.5:32b` was planned, then **dropped** to limit time
  spent: the error rate had stopped falling across versions, so further tuning was unlikely to
  change the conclusions.
- **Frozen: prompt v5 (fingerprint `9f0d0e59`) with `qwen2.5:14b`.** All 151 episodes are tagged
  in one run with this prompt and model. Remaining errors are measured by the 30-episode
  hand-check; agreement is reported per tag, and tags with poor agreement are reported as
  unreliable (their hypotheses go in the "can't tell" bucket).
- All 21 pilot episodes have now been seen during tuning, so pilot scores are optimistic; the
  hand-check is the honest accuracy measure.

**4d. How quotes are checked (refines Amendment 2, item 4).** The fan-wiki text was scraped with
extra spaces around links (e.g. "Erica Flynn , a murderer"), so word-for-word matching rejected
correct quotes. Quotes are compared after removing all punctuation and spacing, and a quote is
accepted if at least 90% of it (by characters) appears as one unbroken run in the recap. This
allows small rewordings ("he's" for "he is") but not invented sentences. A "yes" whose quote fails
is set to "no", and the count is reported per tag.

**4b. H7 widened: "ex-con" becomes "criminal past".** H7 = the victim, an active suspect or the
victim's family has a criminal past from before the case: prison time, prior convictions, a rap
sheet or a criminal record. Being arrested for the episode's own crime does not count.
- **Why:** in the pilot, the victim's son had a drug-related rap sheet but the recap didn't say he
  served time; Prabhav judged him to be exactly what the hunch is about. Recaps rarely state prison
  time, so the narrower rule would mostly measure what recappers happen to mention.
- H7b (red herring) is unchanged: at least one qualifying person who is not the killer.

**5. Not added:** a "team shake-up" hunch (e.g. Lisbon suspended, Jane with a new team) came up
while reviewing the pilot. Because it was formed after seeing tagger output, it is not a
confirmatory hypothesis; if it is ever examined, it is reported as exploratory.

### Amendment 4 (2026-11-29): who does the hand-check, and what counts as poor agreement

**Made after the full tagging run, before reading any of the model's tags for the hand-check
episodes and before any test-set ratings were seen.**

**1. The hand-check episodes.** 30 episodes drawn at random (seed 2026, `make_handcheck.py`) from
the 130 episodes not used in prompt tuning (the 21 tuning episodes would flatter the agreement).
The first draw included S3E23, which shares one two-part fan-wiki recap with S3E24 (a tuning
episode), so it was replaced by the next draw in the same random sequence (S1E02). For the main
analysis, note that S3E23 and S3E24 therefore get identical tags (both are in-sample S3).

**2. Who checks.** A full manual check (30 episodes × 12 tags) was too slow for a side project, so:
- **Claude (Opus 5.5, a much larger model than the tagger) tags the 30 episodes first**, from the
  recaps only, using the same tag definitions, without seeing the tagger's answers.
- The tagger's raw answers are turned into tags by the derive step (quote check per Amendment 3,
  4d) and compared with Claude's, cell by cell.
- **Prabhav rules on every cell where the two disagree**, from the recap and memory of the
  episode. Where they agree, the label stands, though Prabhav may overrule any cell remembered
  differently. The final labels are the reference.
- **Limit (reported in the write-up):** two language models can share mistakes, so cells where both
  agree but both are wrong will be missed. This makes the agreement figures an upper bound.

**3. Poor agreement.** For each tag, the tagger is compared with the final labels. A tag is
**unreliable** if agreement is below 80%, or, when the final labels have at least 3 "yes" cases,
the tagger finds fewer than half of them or more than half of its "yes" answers are wrong. The
hypotheses of unreliable tags go in the "can't tell" bucket (Amendment 3, 4e). The tagger is not
rerun.

### Amendment 5 (2026-11-29): FBI era set from the show's timeline

**Made AFTER the confirmatory results on the test set were seen.** Reported as a correction, with
the original results kept (`results_v1_tagger_fbi_era.csv`) and shown alongside in the write-up.

- **What was wrong:** `fbi_era` came from the tagger, which got it wrong on 18 of 151 episodes
  (6 CBI-era episodes flagged as FBI era, e.g. S5E01; 10 FBI-era episodes missed). The hand-check
  did not catch this, because it compared FBI *involvement* but never the era flag itself.
- **Why it matters:** H3 is set to 0 in FBI-era episodes (Amendment 2), so wrong era flags both
  zeroed out real FBI-involvement episodes and let an FBI-era episode count as H3. `fbi_era` is
  also a control in every model.
- **The fix:** the era is a fact of the show, not a judgment: the team works for the FBI from
  S6E09 (after the time jump) to the end, 27 episodes. `fbi_era` is now set from season and
  episode; H3 = `fbi_involved` on the other episodes. Nothing else changes. H3 in the test set goes
  from 4 to 7 episodes; its hand-check agreement goes from 92% to 96% (still reliable).
- **Why this is not a forking path:** the corrected value is fixed by the timeline, so there was
  no choice to make after seeing results. Both versions are reported.

### Amendment 6 (2026-11-29): H5 (Cho dialogue) not tested

**Decided before any Cho line counts or H5 results were computed.** No transcript has been
analysed for this study.

- **What:** H5 (Cho's share of lines, on the 38 transcript episodes) is not tested. It is
  reported in the write-up as "not run", not as supported, dropped or can't tell.
- **Why:** time. It needs speaker-name cleaning across 38 transcripts, and with 38 episodes it
  had little power to detect anything but a large effect.
- **Consequences:** the Holm family for the secondary hypotheses is the 8 that were tested
  (H1, H2, H3, H4, H6a, H6b, H7, H8), not 9. Dropping a test can only make the remaining Holm
  corrections slightly less strict; this is stated in the write-up. The transcript-vs-recap
  agreement check planned in Amendment 1 also used these transcripts and is not run either; the
  30-episode hand-check (Amendment 4) is the only check on tag accuracy.
