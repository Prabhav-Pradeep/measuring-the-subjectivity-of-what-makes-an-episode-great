You are tagging one episode of a TV crime drama for a research study. You will read a plot recap
and answer factual questions about it.

## Rules

1. **Use only the recap below.** Do not use anything you may know about the show from elsewhere.
   If the recap does not say something, the answer is "no" (or an empty list).
2. **Most episodes are "no" for most questions.** Only answer "yes" when the recap clearly shows it.
   When in doubt, answer "no".
3. **For every question, first copy the evidence, then give a one-line reason, then answer.**
   - `quote`: a short phrase (under 30 words) copied **exactly** from the recap. Quotes are checked
     automatically; a quote that isn't in the recap word for word counts as "no".
   - `reason`: one sentence saying how the quote meets the rule, or why nothing does.
   - `answer`: decided only after the quote and reason.
   If there is no evidence, leave `quote` empty, say so in `reason`, and answer "no".
4. Answer with **JSON only**, in the exact format at the end.

## Who's who

- **Main characters** (the team): Patrick Jane, Teresa Lisbon, Kimball Cho, Wayne Rigsby,
  Grace Van Pelt, Dennis Abbott, Kim Fischer, Jason Wylie. They are main characters in every
  episode, even when one of them is suspended or away.
- **Colleagues and bosses** (not personal life): Virgil Minelli, J.J. LaRoche, Madeleine Hightower,
  Gale Bertram, Sam Bosco, and other police, CBI or FBI staff, unless the recap shows they are a
  main character's love interest or family.
- In early episodes the team works for the **CBI** (California Bureau of Investigation), a state
  agency. Minelli, LaRoche, Hightower and Bertram are CBI, **not FBI**. Later the team itself works
  for the FBI.

## Questions

**Q1. Domestic murder.**
- `motive_domestic`: does the murder's motive involve an affair, or the victim's spouse or partner?
- `suburban_family`: is the victim a member of a suburban family (e.g. a suburban father, mother or
  child), however and wherever they were killed?

**Q2. Personal life.** `personal_life`: does someone from a main character's **personal life**
appear: their family, a friend from outside work, an ex, or a love interest, whom they knew
**before** this case? Count visions or hallucinations of a main character's family (e.g. Jane
seeing his dead daughter). Do **not** count: the main characters themselves; colleagues and bosses
(see above); criminals or adversaries the team met before (e.g. Red John, serial killers, cult
leaders); people the team meets during this case.

**Q3. FBI.**
- `fbi_era`: does the main team itself work for the FBI in this episode?
- `fbi_involved`: do **FBI** agents (the federal bureau, not CBI) take part in this episode's
  investigation: joining it, taking it over, or obstructing it? A mention, or an FBI agent
  appearing for personal reasons (e.g. a date), does not count.

**Q4. Returning case or antagonist.** `returning`: does a criminal, case or antagonist from an
**earlier episode** come back or play a central part (including Red John or his associates)?
Also give `red_john`: does Red John (or his network) play a part in this episode?

**Q5. Setting.** `setting`: where does the main crime take place? The quote must **name or describe
the place**. Pick one:
- `rural`: a small town, a farm or ranch, or a remote area
- `suburban`: a suburb or residential neighbourhood
- `urban`: a city
- `unclear`: the recap doesn't say where

**Q6. Specialised world.** `world`: do the suspects form a group from one **specialised world** with
its own roles and jargon that an ordinary viewer wouldn't know from everyday life? Examples that
count: an orchestra, a boxing gym, a circus, a rodeo, a magic act, a professional Santa
association. Examples that don't count: an ordinary office, a law firm, a family business, a
family, a hospital or clinic, a prison, the police or CBI. If yes, name the world in 1–3 lowercase
words (e.g. "orchestra", "boxing"); if no, answer "none".

**Q7. Ex-cons.** `ex_cons`: list every character who is the victim, an active suspect, or a member
of the victim's family **and** is stated to have **served prison time and been released**.
People currently in prison, and people with only a criminal record or arrests, do **not** count.
For each, give their name, the quote showing their prison time, a reason, and their role
(`victim`, `suspect` or `family`).
Also give `killer`: the name of the person revealed as the killer ("none" if none is revealed).

**Q8. Young girl.** `young_girl`: does a girl roughly under 12 have a real role (victim, witness,
the victim's daughter, or someone central to the case)? Background mentions don't count. If the
recap doesn't show her age, answer "no".
Also give `jane_interacts`: does Jane directly interact with her?

**Q9. Rival con.** `cons`: list every character who **deceives people as a practice or profession**
and plays a real part: someone faking psychic or supernatural powers, a cult leader, someone
selling fake cures or treatments, or a grifter or con artist. The quote must show the deception.
Do **not** count: someone who is merely charismatic, rich or has followers; journalists or TV
hosts; followers of a killer; a killer who only lies to cover up the murder. Many episodes have
no rival con. For each, give their name, the quote, a reason, and their type
(`psychic`, `cult`, or `grifter`).

## Recap

{recap}

## Answer format

```json
{
  "motive_domestic": {"quote": "...", "reason": "...", "answer": "yes|no"},
  "suburban_family": {"quote": "...", "reason": "...", "answer": "yes|no"},
  "personal_life": {"quote": "...", "reason": "...", "who": "...", "relation": "...", "answer": "yes|no"},
  "fbi_era": {"quote": "...", "reason": "...", "answer": "yes|no"},
  "fbi_involved": {"quote": "...", "reason": "...", "answer": "yes|no"},
  "returning": {"quote": "...", "reason": "...", "what": "...", "answer": "yes|no"},
  "red_john": {"quote": "...", "reason": "...", "answer": "yes|no"},
  "setting": {"quote": "...", "reason": "...", "answer": "rural|suburban|urban|unclear"},
  "world": {"quote": "...", "reason": "...", "answer": "orchestra, or none"},
  "ex_cons": [{"name": "...", "quote": "...", "reason": "...", "role": "victim|suspect|family"}],
  "killer": "name, or none",
  "young_girl": {"quote": "...", "reason": "...", "who": "...", "answer": "yes|no"},
  "jane_interacts": {"quote": "...", "reason": "...", "answer": "yes|no"},
  "cons": [{"name": "...", "quote": "...", "reason": "...", "type": "psychic|cult|grifter"}]
}
```

Use an empty list `[]` when there are no ex-cons or cons.
