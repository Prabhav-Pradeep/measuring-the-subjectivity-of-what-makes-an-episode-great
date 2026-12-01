# What makes a Mentalist episode great? I tested my own hunches

> **Want a semi-detailed read first?** Check out the [short PDF version](SUMMARY.pdf) (2 pages). This README is the full story.

## Before I begin explaining this silly project, here's why it's relevant

Every streaming platform, studio and ad-tech company is chasing the same question I chased here: **what about a piece of content makes people like it?** The catch is that the answer lives in subjective stuff, like story, characters, tone and setting, while the outcome they're optimising (ratings, watch time, clicks) is a number. So the real work is turning story into data ->

1. **Measure the subjective thing.** Take something fuzzy ("this episode has a rival con artist") and turn it into a tag you can defend, for every single piece of content. Netflix famously paid people to hand-tag its whole catalogue into thousands of micro-genres. Today an LLM can read the text and do it in hours, and that's what I did here: a local LLM read 151 recaps and pulled out yes/no facts, each backed by a quote.
2. **Check the measurement.** An LLM that tags confidently but wrongly is worse than useless. So I checked the tags against a second rater on 30 episodes, ruled on every disagreement, and marked the hunches whose tags failed as "can't tell", whatever their result. This is the step most "we used AI to analyse X" projects skip.
3. **Don't fool yourself with the result.** If you test a million hypotheses you WILL find patterns, and most of them will be noise. So I wrote my hunches down before seeing any ratings from the test seasons (I had seen some S3–S4 ones), tested them on seasons they didn't come from, corrected for testing many at once, and worked out how big an effect my data could even detect.

Why this matters for NLP: steps 1 and 2 are applied NLP in its most useful form. They're information extraction, LLM-as-annotator, and grounding every answer in the source text so the model can't just make things up. The same pipeline works on scripts, reviews, ad copy, support tickets or anything else where the signal is buried in text.

And the output isn't just "the model says so". It's actual subject knowledge you can act on: in this show, **the central villain arc is the one clear signal in the ratings** (exploratory, so it needs confirming), and the episodes I *remembered* as great (rival cons) showed no sign of being *rated* higher. That gap between "memorable" and "rated highly" is exactly what a writers' room or a content team would want to know.

It's a small step: one show, 151 episodes. But it's the same discipline at toy scale.

**TL;DR**
- **Question:** do my binge-watching hunches about what makes a great episode predict IMDb ratings?
- **Method:** I preregistered 9 hunches. A local LLM tagged all 151 fan-wiki recaps, and I checked the tags by hand on 30 episodes. A regression then predicted within-season ratings, tested on 103 episodes from seasons I didn't form the hunches on.
- **Result:** my favourite hunch (rival con episodes) showed no sign of a bump (-0.08), though 103 episodes can't rule out a small one. The one clear positive signal is Red John: about +1 season-SD, even after controlling for premieres and finales. It's exploratory, and every preregistered hunch came out "can't tell".

![Each hunch's effect on rating with its 95% confidence interval. Red John is the one clear positive signal.](analysis/chart.png)

Recently, I have been blowing off a lot of work by binging "The Mentalist", but work always catches up, so I thought, hey, maybe I can combine both. So this is my reply to my mother, who says "Questions won't come from the TV show you watch".

The main motivation: I couldn't help noticing that some episodes were distinctly better than the others, despite the show having a very formulaic structure. So I thought, if most of the episode structure is invariant, then there must be some key recurring aspects that make an episode great.

So while I kept binging, I kept an eye out for patterns, without systematically looking up the IMDb ratings (I did see some S3–S4 ones along the way, as the preregistration says). Then, to test my hunches on what makes a great episode, I decided to do this project. And obviously, because I had so much time on my hands and a complete aversion to touching grass.

So, bear with me, and let's have some fun!

## The question

My internal mental model came mainly from my S3–S4 run. The strongest feeling I had was for episodes where Jane has a rival con to deal with, be it Kristina Frye, Bret Stiles or a newbie like Nate Glass.

So the question I asked myself, after forming this and some secondary hunches, was: do others think the same? And what better way to ask that than pulling the IMDb ratings and fitting a regression model.

A more academic version of the problem would be:
"Out of a basket of similar entities, some have certain qualitative features. How do we prove quantitatively that those features affect a scoring function?"

Translating it here -> how do we test whether certain qualitative features (my hunches, what makes an episode great for me) actually drive the scoring function (the IMDb ratings)?

Now, two things to watch out for ->

-> Selection bias: I am no supercomputer, so most of my hunches came from the episodes that made me scream "PEAK" and wake my neighbour up at 3am. There must be episodes that had pieces of the formula that I don't even remember, or that weren't my personal favourites. I have tried my best to be impartial and think long and hard, but this is exactly why the real test happens on seasons I didn't form the hunches on (more below).

-> Rating noise: this is not a deterministic system with all variables known. Plenty of things move a rating: the era of release, variable critiquing (high bars), recency bias (Patrick Jane AURA edits) and review bombing because of some random meme.

So whatever results came out must have suffered from these.

## My hunches

I gave Claude a crude version of my hunches to clean up and define precisely, so that the yes/no for each episode is a fact, not a vibe. Here they are:

| # | Hunch | Expected effect on rating |
|---|---|---|
| **H9 (primary)** | A rival con is in play: a fake psychic, cult leader, grifter, someone who deceives as a practice, not just to hide a murder | Higher |
| H1 | Domestic murder: affair/spouse motive, or a suburban family victim killed at or around home | Lower |
| H2 | Someone from a main character's personal life shows up (family, past, love interest) | Higher |
| H3 | FBI agents work the case (CBI era only) | Higher |
| H4 | A returning case or villain, Red John included | Higher |
| H5 | Cho gets a lot of lines | Higher (not tested, see below) |
| H6a | Rural setting | Higher |
| H6b | A specialised world the team walks into for the first time (an orchestra, a boxing gym, professional Santas) | Higher |
| H7 | The victim, a suspect or their family has a criminal past | Higher |
| H8 | A young girl (under 12) has a real role | Higher |

H9 was the one I'd have bet on, so it got tested alone as the primary hunch. The rest are secondary.

## How I tested it

First thing I did was write down my hunches and commit them, so there's proof that I didn't go back and change them after seeing the results. For that, check out the preregistration file, with its dated amendments and matching commit history.

To prevent overfitting (like there would be any, *scoff*), I tested mainly on episodes I hadn't analysed. Most of my observations came from S3 and S4, so naturally S1, 2, 5, 6 and 7 became the test set. The Mentalist has 151 episodes, and removing S3 and S4 leaves 103 to test the theory on. I also ran the same experiment on S3 and S4 and marked it "in-sample".

Now, what is the pipeline here? Let's break it down from first principles ->
We have a bunch of episodes, each with a score attached to its head, and we are hypothesising that they have features which affect this score. So this is nothing but a simple regression problem. So what's the catch?
The catch is, the features are not some neat and tidy Excel column. They are occurrences of the hunches above, buried inside the episodes.

So first we have to tag every episode with the features it shows, then build a table of features and scores, then run the regression on it.

**Step 1: Getting the features**

Tagging 151 episodes by hand would mean rewatching or reading through entire seasons. That would utterly spoil my watch time, and I'd waste tens of hours doing it. Meh, who cares (I do).

So, to make this smoother and more "PEAK", I got an LLM to do it for me: a local LLM (Qwen 2.5 14B, run on a free Kaggle GPU) read each episode's recap and answered factual questions, with a quote from the recap as proof. Code then turned the answers into yes/no tags, using the exact rules from the preregistration, and threw out any "yes" whose quote wasn't actually in the recap.

Why recaps and not transcripts? I only had transcripts for 38 of the 151 episodes, and even with those:

A. A lot is shown or implied, never said. The setting could be rural without a single line of dialogue saying so.
B. The age and relationships of characters aren't clear, because in a transcript they're just a name.

Wikipedia's summaries were too thin (median 157 words, some under 80), so I pivoted to the fan-wiki recaps: dense, detailed, and hitting all the main nodes of the story. Every one of the 151 episodes has one (337 to 3,875 words, median 1,383). Longer recaps give the tagger more chances to say "yes", so recap length went into the regression as a control.

The data came together like this:
1. The episode list (151 episodes, titles, IMDb IDs) from IMDb's public datasets.
2. The recaps from the fan-wiki, matched to each episode by title, with the exact page version saved.
3. The ratings from IMDb's ratings file, joined on the IMDb episode ID only after the tags were frozen. Every episode had at least 2,300 votes (median 3,274).

**Step 2: Is the tagger actually tagging correctly?**

Claude and I played our parts here. We tested the prompt on small batches of 5 S3–S4 episodes. I wrote down what I remembered the answers to be before seeing the model's output, then we compared and found the model's blind spots.

I could have done some fine-tuning here, but I decided to sharpen the questions instead. This is not complicated stuff, so fine-tuning would have been overkill. After 5 rounds of tightening the questions around the model's blind spots, I froze the v5 prompt and ran it on all 151 episodes.

And it did it! The full run took about 2 hours. Remember, the prompt was tuned only on S3 and S4; S1, 2, 5, 6 and 7 were tucked away for testing.

Then came the real check. 30 random episodes (none from the tuning batches) were tagged blind by Claude, a bigger model, and compared with Qwen's answers. They disagreed on 60 answers, and I stepped in to resolve each one: I researched the episode, read Reddit threads and dug through my memory. Any tag that failed the accuracy bar was automatically marked "can't tell", whatever its result.

NOW 1 MAJOR MILESTONE IS COMPLETE: we have a living, breathing dataset with concrete 0/1 features.

**Step 3: The regression**

NOW HERE COMES THE INTERESTING PART. But what are we predicting? The raw IMDb scores? Nah. If we take raw scores, the signal gets muddy: we can't separate the greatness of an episode from the greatness of its season. If an episode is rated higher than some random episode from another season, it could be because it's great, or just because its season was better.

So how do we extract the signal? If you guessed normalising the scores and using z-scores as the final 'y' in the regression, you're right. The important part is that the mean and SD used to calculate each z are that *season's* mean and SD, not the overall ones. That way every season is on the same scale, and an episode's score says how much better it is than the rest of its own season.

Then one regression with all the hunches at once, plus controls (season, FBI era, recap length). Each hunch gets a one-sided test (it only counts if it goes the way I predicted), the 8 secondary hunches get a Holm correction (test 8 things and one will look lucky by chance), and I set a rule in advance: an effect has to be at least 0.3 season-SDs to matter.

Before touching the real ratings, I ran the whole pipeline on FAKE random ratings. Random ratings should show nothing, and they did. I also planted a fake effect on purpose, and the regression found it. That proved the code works, without me peeking at the real results. (Whether a real result is just chance is what the p-values and confidence intervals are for.)

Once the real results rolled in, I ran:
- **The main test:** H9 as primary, the other 8 with Holm correction.
- **The S3–S4 run:** is my favourite hunch at least true in the seasons it came from?

And based on those, some exploratory tests:
- **H4 split up:** returning cases without Red John, and Red John on its own.
- **The finale check:** is the Red John bump real, or is it just that Red John shows up in season premieres and finales, which are naturally the highlights of any show?
- **Power:** how big would an effect have to be for 103 episodes to catch it?
- **Co-occurrence:** which features usually show up together?

## What I found

Now this is the grand reveal, and the results weren't what I hoped for:

| Hunch | Episodes | Effect (season-SDs) | 95% CI | Verdict |
|---|---|---|---|---|
| H9 rival con (primary) | 28 | -0.08 | -0.58 to +0.41 | can't tell |
| H1 domestic murder | 16 | -0.28 | -0.82 to +0.25 | can't tell |
| H2 personal life | 19 | -0.03 | -0.52 to +0.45 | can't tell |
| H3 FBI | 7 | -0.29 | -1.08 to +0.50 | can't tell |
| H4 returning / Red John | 22 | +1.13 | +0.53 to +1.73 | can't tell (unreliable tag) |
| H6a rural | 13 | -0.57 | -1.02 to -0.12 | can't tell (unreliable tag) |
| H6b new world | 7 | -0.80 | -1.80 to +0.21 | can't tell (unreliable tag) |
| H7 criminal past | 29 | +0.08 | -0.37 to +0.53 | can't tell |
| H8 young girl | 7 | +0.68 | -0.24 to +1.60 | can't tell |

*Test set: S1, 2, 5, 6, 7 (103 episodes). The chart at the top shows the same numbers. All the verdicts are "can't tell", so read the notes below as leans, not results.*

My rudimentary carbon-based pattern recognition system took two major slaps:

1. **The rival con episodes were just like any other episode** (-0.08). I was simply biased because I liked watching Jane go head to head with another mid psychic. I wasn't ready to let up, so I checked whether the claim at least held in S3–S4, where it came from. Disappointed there too, nohh... -0.03, basically zero. So there's no sign of it even in the seasons that gave me the hunch. Memorable, but not visibly higher-rated. (The intervals are wide and the tag is noisy, so officially: can't tell.)

2. **Viewers didn't seem to like the rural procedurals** (-0.57, and the same direction in S3–S4). I liked them for being gritty, mysterious and scary, but those same things can put off comfort watchers. Interesting finding, but lightly held: the rural tag failed the hand-check (it caught only 3 of the 7 rural episodes), so it's a lean, not a result.

The only chit I called that kind of paid off was **H8, the episode has a young girl in it** at +0.68. It makes sense, because these kids usually open a window into Jane's emotional state and his grief, and bring depth to the show. But it's not concrete: only 7 episodes, and after the correction it's nowhere near significant.

**What does predict the ratings? Red John.** This is the strongest signal I got, and I tested it from multiple angles:
RED JOHN EPISODES ARE (ALMOST ALWAYS) CERTIFIED BANGERS. With everything else in the model held fixed, the 20 Red John episodes rate +1.33 season-SDs higher (95% CI +0.70 to +1.96). In the raw ratings, a typical one beats about 85% of its season, and 17 of the 20 are above their season's average. The same pattern shows up in S3–S4 (+1.00 for H4).

Then I went one step further: is this Red John, or just a coincidence because Red John usually appears in premieres and finales? The premiere/finale control shows that premieres and finales seem to get their own bump (+0.87, CI -0.05 to +1.79), but RED JOHN STILL HOLDS UP at +1.04 (CI +0.25 to +1.84) on top of that.

One honest asterisk: "Red John on his own" wasn't one of my preregistered hunches, it came out of splitting H4. So it's exploratory: a strong pattern, not a confirmed result. (And returning cases *without* Red John? Only 2 episodes were tagged, so that test told us nothing.)

**So why is almost everything "can't tell"?** Power. With 103 episodes, the study could only reliably catch effects of about 0.6 season-SDs and up, and over 1 for the rarer tags. I said 0.3 would matter. Catching 0.3 would need around 400 episodes, and the show only has 151. Only a monster like Red John clears that bar.

## What went wrong along the way

The tagger got the FBI-era flag wrong on 18 episodes, and my check didn't catch it. This matters because from mid-season 6 onwards (S6E09), Jane and the gang work *for* the FBI, so "the FBI gets involved" stops making sense as a feature. I noticed this after seeing the results. I fixed it by tagging the era from when the FBI arc starts. That's a fact, not a judgment call, but because I made the fix after seeing results, it's written up as a dated amendment and I kept both versions. The results barely changed.

The tagger has one big blind spot: it reads one recap at a time and can't remember the earlier ones. So it can't spot a returning villain unless the recap says so, and "returning villain" ended up clouded by Red John, the main overarching villain of the series.

I dropped the Cho hunch. I just like his character and didn't think it would turn up anything crazy, so I skipped it, and wrote the amendment before computing anything for it.

And the first tagger never even got going: a small 3B model running on my laptop CPU got stuck in a loop on episode 1, spitting out 7,500+ tokens without finishing. So I moved to Kaggle's free GPUs and a 14B model.

## Something I noticed

Now let's geek out for a moment about the show itself ->
H1 (domestic murders) and H2 (team members' families or personal lives) never occur in the same episode: 0, where chance would predict about 3. That could be a coincidence, but here's what I think ->

o1 -> The writers didn't want to put us in an uncomfortable spot by raising personal stakes for a beloved character. That keeps us detached and keeps the team happy, so Jane's actions seem more "appropriate".
o2 -> The writers didn't want to dilute the core tragedy of the show: the murder of Jane's family. That was a homicide that happened to the family of a core character, so putting another high-stakes, character-defining family tragedy next to it would weaken the main driving force of the story.

Those are my 2 cents. One caveat: I spotted this after the fact, while looking at 45 pairs of tags, and with that many pairs one of them is quite likely to look this extreme by chance. So it's a hypothesis to test on another show, not a finding.

## Limits

- It's just 1 show with only 151 episodes, which is too few to pin down small effects.
- IMDb ratings don't map 1-to-1 onto how good an episode is, and IMDb raters aren't everyone.
- Recap-based tags miss things.
- The rival con tag, the one I cared most about, is noisy. It only just passed the hand-check: the check sample had just 3 real rival con episodes, and half of the episodes Qwen tagged as having one didn't. Qwen tagged 43 of the 151 episodes as having a rival con, probably too many. A noisy tag drags its effect toward zero, so a small real effect could be hiding in there.

## What's in this repo

Start with [PREREGISTRATION.md](PREREGISTRATION.md): the hunches and rules, written before any test-season ratings were seen (some S3–S4 ratings had been), with dated amendments.

```
PREREGISTRATION.md   the hunches and rules, before any ratings
data/                episode list, recaps, and the final tags (tags.csv)
tagging/             the LLM prompt, the tagging run, answers -> tags
handcheck/           checking the tags by hand on 30 episodes
analysis/            the regression, power, co-occurrence, the chart
```

| Step | Folder | Files |
|---|---|---|
| 1. Episode list and recaps | `data/` | `build_episode_list.py` → `episodes.csv`; `fetch_fanwiki.py` → `fanwiki.csv`; `fetch_summaries.py` → `summaries.csv` (Wikipedia, used early on) |
| 2. LLM tagging | `tagging/` | `tagging_prompt.md` (the frozen v5 prompt), `tag_episodes.py`, `kaggle_tagging.ipynb` → `tags_raw_qwen2.5-14b_prompt-9f0d0e59.jsonl` (the full run). Earlier prompt versions' pilot runs are in `pilot_runs/`, and my answers for the pilot episodes are in `pilot_answer_key.md`. |
| 3. Answers → tags | `tagging/` → `data/` | `derive_tags.py` → `data/tags.csv` (one row per episode, 0/1 tags; drops any "yes" whose quote isn't in the recap) |
| 4. Hand-check | `handcheck/` | `make_handcheck.py` → `handcheck.csv`, `handcheck_recaps.md`; `handcheck_claude.csv` (blind second rater); `compare_handcheck.py` → `disagreements.csv`; `rulings_quiz.html` → `rulings.csv` (my rulings); `apply_rulings.py` → `handcheck_final.csv` |
| 5. Analysis | `analysis/` | `analyze.py` → `results.csv` (test set) and `results_s34.csv` (run with `python analysis/analyze.py s34`); `results_v1_tagger_fbi_era.csv` is the version before Amendment 5 |
| 6. Extras | `analysis/` | `power.py` (minimum detectable effects), `cooccurrence.py` (which tags appear together), `make_chart.py` → `chart.png`; `make_summary_pdf.py` → `SUMMARY.pdf` (the short version) |

Every script finds its files from its own location, so you can run it from anywhere, e.g. `python analysis/analyze.py`.

IMDb ratings aren't included. `analysis/analyze.py` reads IMDb's `title.ratings.tsv.gz`, which you can download from [IMDb's datasets page](https://developer.imdb.com/non-commercial-datasets/). Change the ratings path in `analyze.py` (step 1) to where you saved it.

## Credits and how this was made

- **Episode recaps:** [The Mentalist Wiki](https://thementalist.fandom.com) (fan-wiki), CC BY-SA. Episode summaries used early on: Wikipedia, CC BY-SA. The files containing their text (`data/fanwiki.csv`, `data/summaries.csv`, `handcheck/handcheck_recaps.md`) stay under CC BY-SA.
- **Ratings and the episode list:** IMDb non-commercial datasets.
- **AI help:** I came up with the hunches, the rules for each tag, the rulings on every disagreement and the interpretations, and I wrote the analysis code with guidance and review. Claude (an AI assistant) helped turn my hunches into precise definitions, wrote the scrapers and the tagging prompt, wrote parts of the code, and did the blind second tagging for the hand-check. Qwen 2.5 14B did the tagging itself.
