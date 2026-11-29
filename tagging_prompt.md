You are tagging one episode of a TV crime drama for a research study. You will read a plot recap
and answer factual questions about it.

## Rules

1. **Use only the recap below.** Do not use anything you may know about the show from elsewhere.
   If the recap does not say something, the answer is "no" (or an empty list).
2. **Every "yes" needs a quote:** copy a short phrase (under 30 words) **exactly** from the recap
   that shows it. The quotes are checked automatically against the recap; a quote that isn't in the
   recap word for word counts as "no".
3. Answer with **JSON only**, in the exact format at the end. No text before or after it.

## Main characters

The main characters are: Patrick Jane, Teresa Lisbon, Kimball Cho, Wayne Rigsby, Grace Van Pelt,
Dennis Abbott, Kim Fischer and Jason Wylie. In early episodes the team works for the CBI
(California Bureau of Investigation); later the team works for the FBI.

## Questions

**Q1. Domestic murder.**
- `motive_domestic`: does the murder's motive involve an affair, or the victim's spouse or partner?
- `suburban_family`: is the victim a member of a suburban family, killed at or near their home?

**Q2. Personal life.** `personal_life`: does someone from a main character's **personal life**
appear: their family, a friend, an ex, or a love interest, whom they knew **before** this case?
Count visions, dreams or hallucinations of a main character's family (e.g. Jane seeing his dead
daughter). Do **not** count: criminals or adversaries the team has met before (e.g. Red John,
serial killers, cult leaders), or work colleagues and bosses. Give who it is and how they're related.

**Q3. FBI.**
- `fbi_era`: does the main team itself work for the FBI in this episode?
- `fbi_involved`: do FBI agents appear and take part in this episode's investigation (joining it,
  taking it over, or obstructing it)? A mention alone does not count.

**Q4. Returning case or antagonist.** `returning`: does a criminal, case or antagonist from an
**earlier episode** come back or play a central part (including Red John or his associates)?
Also give `red_john`: does Red John (or his network) play a part in this episode?

**Q5. Setting.** `setting`: where does the main crime take place? Pick one:
- `rural`: a small town, a farm or ranch, or a remote area
- `suburban`: a suburb or residential neighbourhood
- `urban`: a city
- `unclear`: the recap doesn't say

**Q6. Specialised world.** `world`: do the suspects form a group from one **specialised world** with
its own roles and jargon that an ordinary viewer wouldn't know from everyday life? Examples that
count: an orchestra, a boxing gym, a circus, a rodeo, a magic act. Examples that don't count: an
ordinary office, a law firm, a family business, a family. If yes, name the world in 1–3 lowercase
words (e.g. "orchestra", "boxing"); if no, give null.

**Q7. Ex-cons.** `ex_cons`: list every character who is the victim, an active suspect, or a member
of the victim's family **and** is stated to have served prison time. For each, give their name,
their role (`victim`, `suspect` or `family`), and a quote.
Also give `killer`: the name of the person revealed as the killer (null if none is revealed).

**Q8. Young girl.** `young_girl`: does a girl roughly under 12 have a real role (victim, witness,
the victim's daughter, or someone central to the case)? Background mentions don't count.
Also give `jane_interacts`: does Jane directly interact with her?

**Q9. Rival con.** `cons`: list every character who deceives people **as a practice or profession**
and plays a real part: someone claiming psychic or supernatural powers, a cult leader, or a
grifter or con artist. A killer who only lies to cover up the murder does not count. For each,
give their name, their type (`psychic`, `cult`, or `grifter`), and a quote.

## Recap

{recap}

## Answer format

```json
{
  "motive_domestic": {"answer": "yes|no", "quote": "..."},
  "suburban_family": {"answer": "yes|no", "quote": "..."},
  "personal_life": {"answer": "yes|no", "who": "...", "relation": "...", "quote": "..."},
  "fbi_era": {"answer": "yes|no", "quote": "..."},
  "fbi_involved": {"answer": "yes|no", "quote": "..."},
  "returning": {"answer": "yes|no", "what": "...", "quote": "..."},
  "red_john": {"answer": "yes|no", "quote": "..."},
  "setting": {"answer": "rural|suburban|urban|unclear", "quote": "..."},
  "world": {"answer": "orchestra or null", "quote": "..."},
  "ex_cons": [{"name": "...", "role": "victim|suspect|family", "quote": "..."}],
  "killer": "name or null",
  "young_girl": {"answer": "yes|no", "who": "...", "quote": "..."},
  "jane_interacts": {"answer": "yes|no", "quote": "..."},
  "cons": [{"name": "...", "type": "psychic|cult|grifter", "quote": "..."}]
}
```

Use an empty string for `quote` when the answer is "no", and an empty list `[]` when there are
no ex-cons or cons.
