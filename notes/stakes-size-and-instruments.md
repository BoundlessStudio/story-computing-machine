# Stakes, size, and what the instruments can see

Fifth pass, 2026-11-25. The earlier passes asked what other tools and studies do. This one asked two different questions. What do working writers and editors do to get the things `taste.md` asks for in Jamie's own words: size, danger, a choice that costs, a payoff? And do the scripts in `tools/` see anything real when they are pointed at stories he has already judged?

No story was written for this pass.

## 1. The instruments, checked against stories already judged

Six versions of one story are in the holding area. Jamie sent back the first three for dialogue that "dose not make sense", and called the sixth "good but not the GREAT story". The scripts were run on all six, and on two sets of published fiction cut into samples of about 2,000 words:

- 117 samples of American fiction published in 1961 (the Brown corpus), which `tools/norms.json` is built from;
- 320 samples from 27 public-domain adventure and fantasy books, 1865 to 1922 (Treasure Island, King Solomon's Mines, A Princess of Mars, Dunsany, MacDonald, Nesbit, Kipling, Chesterton, Conan Doyle and others), twelve samples a book. These are nearer his shelf in kind and further from it in date. Only numbers were kept.

| | v01 | v02 | v03 | v04 | v05 | v06 | 1961 fiction | adventure and fantasy |
|---|---|---|---|---|---|---|---|---|
| his verdict | sent back | sent back | sent back | | | good, not great | | |
| median speaking turn, words | 7 | 7 | 8 | 15 | 16 | 16.5 | 14 (middle half 11 to 18) | 16 (11 to 26) |
| turns of 5 words or fewer | 36% | 43% | 40% | 21% | 24% | 21% | 14% (9% to 20%) | 17% (8% to 25%) |
| adverbs ending in -ly, per 1,000 | 1.7 | 1.8 | 0.5 | 1.5 | 2.0 | 1.6 | 11.8 (lowest sample 2.5) | 11.5 (lowest 1.4) |
| glue words (the, of, was) | 57.9% | 54.4% | 57.9% | 56.9% | 59.5% | 59.1% | 50.0% | 53.3% |
| speech tags other than said and asked | 0% | 0% | 0% | 8% | 5% | 5% | 18% | 29% |
| words spoken aloud | 27% | 34% | 30% | 47% | 46% | 45% | 20% | 36% (books run 2% to 89%) |

What this shows.

**The dialogue profile tracks his verdict.** The three versions he sent back have a median turn of 7 or 8 words with more than a third of turns at five words or fewer. Only 2% to 4% of published samples are like that. The three written after the dialogue was mended sit inside the published range. `tools/dialogue_profile.py` now prints the published range and marks talk clipped that far; it marks versions 1 to 3 and none of 4 to 6.

**All six versions are scrubbed.** Published fiction has an -ly adverb about every ninety words. Of 437 published samples, about one in a hundred has two or fewer per 1,000. Every version of the story has two or fewer. Four of the six are above 57% glue words, which no 1961 sample reaches and about one adventure sample in twelve. The same prose has almost no speech tag but "said", almost no dashes, and in the last two versions a third of the usual comparisons. It is prose with everything on a list of faults removed, and it is further from published fiction on the low side than bad prose is on the high side. Every limit in `tools/tells.py` was a ceiling, so nothing could see this. The books on his shelf are mostly told by a teller with a voice, and a teller uses these words.

This is a measured difference, not a proven cause of "good but not great". It is the only thing the counts find that all six versions share and published fiction does not.

**A first reading of the talk share was wrong.** Against the 1961 norms the later versions look far too talky: 45% spoken against an average of 20%. Against adventure and fantasy they do not: the average is 36%, and single books run from almost none to four-fifths. Language Log's counts for genre novels say the same (Sherlock Holmes and Dracula near 47% by characters). The share of speech is now printed and never marked, and the rule of thumb that had been written into the scene writer's instructions is gone.

**The two published sets agree where it matters.** Sixty years and a genre apart, they give nearly the same rates for adverbs (11.8 and 11.5 per 1,000), comparisons (1.6 and 1.5), lists of three (2.9 and 2.5), passives (3.9 and 4.0) and close repeats (9.9 and 9.3). Those limits can be trusted. They differ on glue words, touch and smell, tags other than "said", and speech share, so those are the ones to recalibrate first when his own books go into `shelf/`. A published sample trips one or two counts on average under either set, and five or more less than one time in fifteen.

**A fault in the scripts.** Speech was read across the whole text by pairing quotation marks, so one speech running over several paragraphs with straight quotes could turn the rest of a story inside out. `storyfiles.speech()` now reads one paragraph at a time. The 1961 norms moved by 0.3 of a point.

## 2. What writers and editors do for size, danger, choice and payoff

**Two stakes, tied together** (Donald Maass). What the central person loses, and who else pays. Raising the larger stake means showing more to lose, and it lands only when it is made personal through someone the reader has met. Now premise fields `Stake for them` and `Stake for everyone`, plan point 19 and test 22. The script warns when two scenes risk the same thing.

**Size is felt through figures and a pulled-back passage.** Writers of short fantasy widen a story with a few sentences that step back to show the scale, entered and left through the character; a few exact details imply the rest. A sense of wonder is usually described as the moment the reader learns the thing is larger than it looked. Now premise fields `Scale` and `Widens in`, plan point 20, test 23, and a seventh line in that scene's pack.

**A choice is only a choice if both ways cost** (Robert McKee; Shawn Coyne's "best bad choice" and "irreconcilable goods"). Right against wrong is no choice. This is Jamie's own question: "what is the choice, why dose it matter? what dose it cost?" Now a premise field `Choice`, and test 5 fails a plan where one way costs nothing.

**Suspense needs its outcome** (Brewer and Lichtenstein's structural-affect theory). Readers liked stories that held back an outcome and then gave it far more than the same stories with the outcome left out. Now test 25: each scene but the last leaves a question, and the longest wait ends in a scene.

**Scene, then a beat of reaction** (Dwight Swain). A scene is goal, conflict, disaster; what follows is reaction, dilemma, decision, and the decision is the next scene's goal. Short fiction compresses the second half to a sentence but does not skip it. Now "Let it land" in the scene writer's instructions.

**Editors decide on the first page.** Slush readers say they need who, where and what is wrong by the third paragraph. Now the first scene is always written twice and chosen on its first 250 words.

**Endings editors are tired of** (Strange Horizons). It was not real; a twist that works only because the teller hid something. Now always on the list of the obvious.

**Plot holes** (the FlawedFictions benchmark). Stories from language models contain far more continuity errors than the human originals, and models are poor at finding them by reading through. Now the scene checker goes down the established facts one line at a time.

## 3. Other machines, one more

**Collective Critics** (Bae and Kim, EMNLP 2024). Three critics, each with one criterion and a persona fitted to the story, propose a change to the plan. A leader picks one, and after three rounds an evaluator chooses among the plans from every round. Human judges preferred its plans to those of an earlier outline-driven system for creativity (84% against 57%) and interest (85% against 58%). Taken: plan checks are split between two checkers, and the first plan is kept and set blind against the one that finally passes, since a plan mended to pass a list can come out duller. Not taken: its criterion "unusual story structure", which is what Jamie asked not to have ("not tricks, no weird setup").

**Commercial tools in 2026.** The current round-ups describe the same parts as before: premise, outline, beats, prose, and a story bible. The one thing the leaders have that this machine cannot is a model trained on fiction.

## 4. Also changed

- `taste.md` has a section on what the fiction on his shelf does, read again from the six photographs. The take writer makes one take at the size of that shelf, the plan reader names the nearest book and what it has that the plan lacks, and one of the three voices is a teller with opinions.
- `tools/selfcheck.py` checks that the instructions and scripts still describe each other. Run it after any change.
- Mary Robinette Kowal's rule for how many words a cast and its places need was already in the plan check. Her figures were read again and the check stands as it is.

## Limits

No story has been through this pipeline. The published sets are old; his own books would be better, and `tools/calibrate.py` takes them. Counts find pages to reread. They cannot tell a good story from a great one, and nothing here claims they can.

## Sources

- Mary Robinette Kowal's length formula: Writing Excuses 12.27, <https://writingexcuses.com/12-27-choosing-a-length/>
- Mark Liberman, "Proportion of dialogue in novels", Language Log, <https://languagelog.ldc.upenn.edu/nll/?p=35968>
- Bae and Kim, "Collective Critics for Creative Story Generation", <https://arxiv.org/abs/2410.02428>
- Robert McKee, *Story*, on the crisis as a true dilemma; Shawn Coyne's two kinds of crisis, <https://writershelpingwriters.net/2022/05/using-crisis-to-reveal-character/>
- Dwight V. Swain, *Techniques of the Selling Writer* (1965), scene and sequel
- Donald Maass, *Writing the Breakout Novel*, on public and personal stakes
- Brewer and Lichtenstein, "Stories are to entertain: a structural-affect theory of stories" (1982)
- Strange Horizons, "Stories We've Seen Too Often"; Clarkesworld's submission guidelines
- "Finding Flawed Fictions" (the FlawedFictions benchmark for plot holes)
- Public-domain texts from Project Gutenberg, by way of <https://github.com/GITenberg>
- Reedsy, "The Best AI Writing Tools for Authors (2026)", <https://reedsy.com/studio/resources/ai-writing-tools/>
