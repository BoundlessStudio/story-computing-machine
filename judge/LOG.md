# Judge log

The running record of work on the judge: what was tried, what it showed, what was decided, what comes next. `judge/README.md` holds the plan and the results worth keeping; this holds the trail. Newest entry last.

## When to stop

Keep going until all of these are true, then run the sealed test, report, and end the reminder chain:

1. Three changes in a row have failed to raise the judge's score on the tuning contests, or the score is within the noise of what two human-like readers agree on.
2. The judge has been checked against polish and is not swayed by it, or the sway is measured and corrected for.
3. His three questions (can I follow it, does it have heart, does it make me laugh) are part of what it reports for every story, whether or not the votes back them.

## Decisions made without asking

- 2026-11-26. Work is done in this session with ordinary agents. The slim reader agent would be cheaper, but it needs him to copy a file and restart, and he has said cost is not the concern.
- 2026-11-26. Readers reply to the Agent with the single word DONE and put everything in their report file, so the session's memory is not filled with their summaries.
- 2026-11-26. The standard tuning set is `tune-1`: one level contest from every tuning prompt that has one. Every version of the judge is run on those same pairs, so versions are compared pair by pair.

## Trail

### 2026-11-26, step 0: the plain judge
`base-1`, 60 level tuning contests: 50 right (83%). Sure 14 of 14, fairly sure 29 of 33, coin toss 7 of 13. Details in README.

### 2026-11-26, step 0 again: the plain judge on the standard tuning set
`tune-1`, 152 level tuning contests (one more was left out: its two stories are the same text posted twice; `draw` now leaves such contests out). Plain judge (`judge-0`, opus): 123 right, 81%. Same pairs in the other order: 123 right, 81%. The two readings agree on 140 of 152 pairs, so the judge is steady and it does not favour whichever story it reads first. Its misses are the same misses both times.

### 2026-11-26, step 1: what winners have (`study-1`)
Ten readers, 60 study contests with votes showing. With hindsight they would have picked the winner in 52 of 59. What separated winners, most often first: an ending that pays off; the prompt's own hook delivered; one idea of its own; easy to follow; a voice and one tone; it builds; someone acts. Clean prose did not separate. Their questions became `judge-2.md`.

### 2026-11-26, steps 2 and 3: versions of the judge, all on `tune-1`
| version | what changed | right of 152 |
|---|---|---|
| judge-0 | plain reader (opus) | 123, 81% |
| judge-0, other order | same pairs flipped | 123, 81% |
| judge-0 on fable | the other model | 126, 83% |
| judge-1 | told what readers reward, from study-1 | 111, 73% |
| judge-2 | answers 15 questions about each story, then chooses | 123, 81% |
| judge-2's answers, weighted | weights fitted on 150 fresh study contests (`study-2`, `judge/weights-2.json`) | 125, 82% |
| judge-3 | told to read like someone scrolling the page | 121, 80% |
| any panel of these | pooled by how sure each was | 120 to 124 |

On `study-2` (150 level study contests, blind): judge-0 126 right (84%), judge-2 126 right (84%).

What this shows. Telling the judge what to look for makes it worse: it starts applying the rule ("I followed the ending rule, but the idea pulls the other way") in place of reading. Asking it questions does no harm and no good to its choice. A different stance, a second model and panels change nothing. The plain reading is the judge, at about 82%, and 16 of the 152 pairs are missed by every version.

How sure it says it is can be trusted: across all runs `sure` is right about 97 times in 100, `fairly` about 80, `toss` under 60.

Which questions the votes back (judge-2's answers, `study-2` then `tune-1`: contests where the readers' choice had more of it / less of it): follow 83/15 and 83/15; ending 101/20 and 97/27; hook 102/22 and 91/28; tone 85/20 and 63/14; heart 69/23 and 68/23; laugh 74/30 and 74/30; clean 77/28 and 69/28. His three questions are all backed by the votes, and `follow` carries the largest weight of any question in the fit.

### 2026-11-26: the contests every judge misses (`study-3`)
Six readers studied, with votes showing, the 27 study-2 contests that both blind judges missed or split on. They called 11 `missed`, 16 `taste`, none `unexplained`. They agree on the direction of the judge's error: it rewards sentence-level craft, voice and clever conceits and forgives a story that stops at its set-up; the site's readers reward delivery (the prompt's situation played out, a full arc, a last line that lands at a glance, someone to root for) and forgive rough prose. This was written with the result in view, and when the same advice was given to the judge beforehand (judge-1) it did worse, so it is a description of the gap, not a fix.

### 2026-11-26, step 4: is the judge swayed by polish? Yes.
Every `tune-1` story was rewritten by the writer model in better sentences with the story kept as it was (`judge/polish-restyle.md`; one story was left out because the rewriter rightly would not rewrite it). Plain judge on the same pairs:

| pairs | right |
|---|---|
| untouched | 123 of 152, 81% |
| loser rewritten, winner as posted | 107 of 152, 70% |
| winner rewritten, loser as posted | 131 of 151, 87% |
| both rewritten | 112 of 151, 74% |

Of the 117 pairs the judge gave to the winner twice when untouched, 13 go to the loser once the loser is rewritten (11%); other plain readings of the untouched pairs move 2 or 3. So better sentences alone carry about one clear contest in nine. A machine-written story has those sentences for free, so set against a story as a person posted it, the judge will favour ours for a reason the readers' votes do not support. With both rewritten the judge still agrees with the readers 74% of the time.

### 2026-11-26: telling the judge about the tidying does not help (`judge-4`)
A judge told only that some stories had been tidied since the vote: 119 of 152 on untouched pairs (78%), 111 of 152 with the loser rewritten (73%, against the plain judge's 70%). It does not stop the sway and it costs a little on untouched pairs. Dropped. That is five changes in a row that did not raise the tuning score.

With both stories rewritten the plain judge is right 112 of 151 (74%), and when it says `sure` there it is right 31 of 32. With only the loser rewritten its `sure` falls to 22 of 25. So the judge's sureness can be trusted when the two stories are in the same state and not when one has been polished.

### 2026-11-26: a judge of one story on its own (`reader-solo.md`)
Every `tune-1` story read alone, never both stories of a pair by one reader: the 15 questions and a mark out of ten for how glad the reader was to have read it.

- The marks use the range (1 to 8, most between 2 and 6). Stories that won their contest average 4.9, stories that lost 3.7. A story marked 7 or 8 had won its contest 16 times in 21; a story marked 1 or 2 had lost 37 times in 42.
- Setting the two marks of a contest side by side picks the readers' choice 96 times in 127 where the marks differ (76%), 66 of 81 where they are 2 or more apart (81%), 46 of 53 where 3 or more apart (87%). The weighted questions alone: 113 of 152 (74%).
- Polish barely moves it. The same stories rewritten in better sentences average 4.5 against 4.3 as posted, and the answers on follow, heart, laugh, hook and ending do not move at all (only `clean` does). Reading the rewritten stories alone ranks the contests about as well (71% where marks differ, 83% at 2 apart).
- A second reading averaged in does not sharpen it.

So there are two instruments. The pair judge is the sharper (81 to 84%) but follows polish; the solo mark is blunter (about 75%) but nearly ignores polish and gives a level for a story with no rival.

### 2026-11-26: the judge is finished; the sealed test is set
The stop conditions are met: five changes in a row failed to raise the tuning score; the sway from polish is measured and the rules of use below correct for it; his three questions are in every report and the votes back all three.

**The judge.** `judge/judge.md` (two stories; the same text as judge-2) and `judge/reader-solo.md` (one story). Rules of use:
1. Never give the judge rules about what wins. It reads; it is asked questions; it chooses.
2. The pair judge is used only on two stories in the same state: two of ours, two as people posted them, or ours against a person's story that our writer has rewritten first.
3. Its `sure` stands. Its `fairly` is right about four times in five. Its `toss` is no verdict.
4. A story with no rival, and ours against people's stories as posted, go to the solo reader: the questions and the mark.

**Pass marks for the sealed test, set before the sealed split is opened.** One level contest from every sealed prompt that has one, run once:
- pair judge: right in at least 78% of contests, and right at least 93% of the time when it says `sure`;
- solo reader: where the two marks of a contest differ, the higher mark is the readers' choice at least 70% of the time, and at least 78% where they are 2 or more apart.
Whatever the sealed test shows is reported as it comes out. The judge is not changed afterwards on the strength of it.

### 2026-11-26: the sealed test, run once (`sealed-1`)
135 level contests, one from every sealed prompt that has one.

| instrument | pass mark | result | |
|---|---|---|---|
| pair judge, all contests | 78% | 103 of 135, 76% (true rate between 68% and 83%) | missed by three contests |
| pair judge, when it says `sure` | 93% | 44 of 46, 96% | passed |
| solo reader, where the two marks differ | 70% | 92 of 117, 79% | passed |
| solo reader, marks 2 or more apart | 78% | 65 of 78, 83% | passed |

The pair judge came in under the mark I set from the tuning figures (81%, 83%, 84%). Taken with those, its true rate is about 79 or 80 in a hundred, not the 82 the tuning runs suggested. Its `fairly` was right 51 times in 71 and its `toss` 8 in 18. The solo reader did as well on sealed as the pair judge: marks 3 or more apart were right 41 times in 44, a story marked 7 or more had won its contest 23 times in 26, and a story marked 2 or less had lost 25 times in 31. Winners averaged 5.0 and losers 3.7, the same as on tuning.

His three questions on the sealed contests (pair judge's answers; the readers' choice had more of it / less of it): follow 69/19, heart 59/20, laugh 68/21.

Nothing is changed on the strength of this. Afterwards, on tuning pairs only, the pair judge's choice was pooled with the two solo marks: 123 of 152, the same as the pair judge alone. That is the sixth change that did not raise the score, and the judge is left as it is.

### 2026-11-26, late: he wants it better still
I told him the judge was finished and that I was not renewing the reminder. He sent the request for the reminder again, word for word. So "When to stop" at the top of this log is overruled: the chain ends when he says stop, and the reminder is scheduled again.

A first try at marking our own work (`judge/versus.py`, 40 tuning prompts, one plain pass of the writer) did not run: the writer model has hit its usage limit until 2 December. The hand-offs are in `tmp/writer/base-1/handoffs/`. It can be run on opus in the meantime, or on the writer model after that date.

What is left to try on the judge, none of it a rule about what makes a story good:
1. **Anchors.** Show the judge other replies to the same prompt with the votes each got, then the two stories. The contests it misses are mostly matters of what that crowd went for, and the other replies show it. (`batch --anchors 3`, `judge-5.md`.)
2. **Worked contests.** Show it a few study contests with the votes and no commentary before it judges. (`batch --examples study-1:3`.)
3. **A third reader model** (sonnet) for the plain judge, alone and in a panel.
4. **Judging the story and not the sentences.** A reader retells each story plainly (what happens, the turn, the last beat) and the judge chooses between retellings. If that holds up it cannot be swayed by polish.
Any version that beats the plain reader on tuning pairs is then tested on prompts from a shard of the source that has never been opened (the raw shards are in `/home/claude/lab/wp/raw/`), because the sealed split has been used.

### 2026-11-27: anchors do not help (`judge-5`)
The judge was shown three other replies to the same prompt with their votes before each pair. On the 120 pairs read (of 148 that have enough other replies): 94 right (78%); the plain judge got 91 and 95 on the same pairs. Of the 23 pairs the plain judge missed in both orders, the anchored judge got 3. It kept all 89 the plain judge got twice. So seeing what that prompt's readers voted for does not move it: it misses the same contests. The last five hand-offs were not run.

Identical stories posted twice on one prompt (45 such pairs outside the sealed split) show how far votes move with nothing in the text to explain it: of the five where one copy got 20 votes or more, four got at least twice the other copy's votes (3,000 against 1; 115 against 1; 33 against 2; 30 against 7). A repost is a special case, so this is not a measure of the noise, but it is a reminder that some contests cannot be called from the text.

### 2026-11-27: worked contests and a third model do not help either
- Shown three finished study contests with the votes before judging (`judge-0-examples`): 119 of 152 (78%).
- The plain judge on sonnet (`judge-0-sonnet`): 116 of 152 (76%). Opus, fable and sonnet pooled: 125 (82%).
- Seven plain readings of the same 152 pairs now exist (three models, both orders, with questions, scrolling, with examples). All seven agree on 116 pairs and are right on 101 of those (87%). On 15 pairs (one in ten) all seven chose the story the readers did not. A majority of the seven is right on 120 (79%).

So thirteen versions have been tried and the plain reader is not beaten. About one contest in ten goes against every reader, whichever model reads and whatever it is shown, and the votes on identical reposts suggest part of that is not in the text at all. What can still be made better is not the hit rate on votes but (a) how little the judge follows polish and (b) how steady the mark out of ten is from reader to reader.

### 2026-11-27: a judge that polish does not move (`judge-6`, choosing between plain retellings)
A reader (opus, `judge/retell.md`) retold every `tune-1` story plainly: what happens, in order, the turn, the last beat, what each joke is, about a third the length, none of the writer's phrasing. The pair judge (`judge/judge-6.md`) was shown the two retellings and never the stories.

| what the judge was shown | plain judge | retelling judge | solo marks, where they differ |
|---|---|---|---|
| both stories as posted | 123 of 152, 81% | 114 of 152, 75% | 96 of 127, 76% |
| the losing story rewritten in better sentences, then (for the retelling judge) retold | 107 of 152, 70% | 116 of 151, 77% | 89 of 129, 69% |

- When the loser was rewritten, the plain judge changed its choice to the loser on 17 pairs and to the winner on 1. The retelling judge changed to the loser on 7 and to the winner on 10: that is two readings differing, with no lean toward the polished story.
- Its `sure` was right 15 times in 15 and 20 in 20, but it says `sure` on only one pair in eight or ten.
- It does not find the contests the plain judge misses: of the 15 pairs every plain reading gets wrong, it got 1. It agrees with the plain judge on 129 pairs; where they differ the plain judge is right 16 times to its 7. Pooled with the plain judge: 125 of 152. Pooled with the solo marks: 117.
- So what happens in a story carries about 75 points of the 81; the telling carries the rest, and the telling is also what makes the plain judge follow polish.

A correction to the solo reader's entry above. Polish adds 0.2 to 0.3 to the average mark, for winners and losers alike (losers 3.75 to 4.02, winners 4.89 to 5.05). That is small as a shift in the mark, but when only one of two stories is polished it is enough to turn close calls: ranking by mark falls from 76% to 69%. The mark is steadier under polish than the plain pair judge only where two marks are well apart.

What this changes in use: to set a story of ours beside a person's story as posted, have both retold by the same reteller and give the retellings to `judge-6`. It is right 75 to 77 times in a hundred whatever state the sentences are in. The plain pair judge stays the instrument for two stories in the same state.

### 2026-11-27: the mark out of ten is already steady, and reference stories do not sharpen it
Three more solo readings on opus: the `study-2` stories once, the `tune-1` stories a second time (`reader-solo-b`), and the `tune-1` stories a third time by a reader shown three marked stories first (`judge/reader-solo-ref.md`: a 1-vote story marked 2, a 6-vote story marked 5, a 669-vote story marked 8, all from `study-2`; `solo --refs`).

- **On a second set.** `study-2`, 150 contests: where the two marks differ the higher is the readers' story 104 times in 127 (82%); 2 or more apart 75 in 84; 3 or more apart 45 in 47.
- **Two plain readings of the same 304 stories** give the same mark 155 times (51%) and marks within one of each other 291 times (96%); only one story moved by 3. The two sets of marks correlate at 0.87, with the same average (4.31 and 4.28). The questions get the same answer about four times in five (hook 72%, the lowest; scene 84%, the highest). The second reading ranked the contests as well as the first: 99 of 129 against 96 of 127.
- **With the three marked stories in front of it** the reader's marks correlate with a plain reading at 0.87, which is what two plain readings do with each other. Where its two marks differ it is right 95 times in 118 (81%), but it leaves more contests level (34 against 25), so over all 152 it is no better (74% counting a level pair as half, against 71% and 73%).
- **Adding readings** removes level pairs and nothing else: two added, 108 right, 35 wrong, 9 level; three added, 108 right, 37 wrong, 7 level. Three readings averaging 2 or more marks apart: 58 right, 6 wrong. Pooled with the pair judge: 123, the pair judge's own figure.

So the mark was not unsteady, and that is not what holds it at three in four. One reading is enough; a second is worth having only to break a level pair. `reader-solo.md` stays as it is.

### 2026-11-27: a mark from the retelling does not lean toward polish, but it is a weaker mark
The solo reader was given the retellings in place of the stories (`judge/reader-solo-retold.md`: the nine questions that are about what happens, and the mark), once with every story retold as posted and once with the losers rewritten in better sentences before they were retold.

| | right, of the pairs its marks separate | losers' average mark |
|---|---|---|
| mark from the story, both as posted | 96 of 127, 76% | 3.75 |
| mark from the story, loser rewritten | 89 of 129, 69% | 4.02 |
| mark from the retelling, both as posted | 83 of 120, 69% | 4.27 |
| mark from the retelling, loser rewritten first | 83 of 120, 69% | 4.29 |

- Rewriting the loser moved its retold mark up 38 times and down 35: no lean. The winners' retellings, read twice by different readers, got the same mark 82 times in 152 and within one 146 times.
- The mark from a retelling and the mark from the story itself correlate at 0.70 (two readings of the story: 0.87). Marks 3 or more apart from retellings: 36 right, 5 wrong.
- So for one story with no rival there are two marks, and neither is good: from the story, three in four but it gives a polished story about a quarter of a mark it has not earned; from the retelling, seven in ten and no lean. For two stories the retelling pair judge (75 to 77%) is better than either.

### 2026-11-27: a fuller retelling is no better than a short one
Every `tune-1` story was retold again at length (`judge/retell-full.md`: every beat, every exchange, every joke's set-up and pay-off; the retellings came out at about 85% of the stories' length, against 50% for the short ones). The retelling judge on these: 114 of 152 (75%), `sure` 19 of 19. The short retellings gave 114 of 152. So how much of the story a retelling keeps does not matter once the writer's own words are gone: what happens is worth 75, and the six points above that are in the telling. The short retelling stays. (Four of the nineteen hand-offs for retelling the rewritten losers at length were run before this was scored; the rest were not needed.)

Across the three runs of the retelling judge its `sure` has been right 54 times in 54.

### 2026-11-27: the retelling judge on a second set
The `study-2` stories were retold and judged the same way: 122 of 150 (81%), against the plain judge's 126 (84%) on the same contests. Its `sure`: 17 of 18. Over both sets, 302 contests: plain judge 249 (82%), retelling judge 236 (78%). Where the two agree (259 contests) they are right 221 times (85%); where they differ the plain judge is right 28 times and the retelling judge 15.

So the working figures are: a reader of the stories, 82 in a hundred; a reader of plain retellings, 78, and not moved by how well either story is written.

### 2026-11-27: the judge's first reading of our own stories, and what it cannot tell us (`base-2`)
A plain writer (opus, given the prompt and nothing else; the writer model is out of quota until 2 December) wrote to the first 40 `tune-1` prompts. `judge/versus.py` now has a `retell` step and three pair tests. Against the people's stories on the same prompts:

| test | ours chosen |
|---|---|
| retold, against their winning story (`judge-6`) | 36 of 40 |
| retold, against their losing story | 40 of 40 |
| as written, against their winning story as posted (plain judge, which leans to polish) | 40 of 40 |
| as written, against their winning story rewritten by our writer | 39 of 40 |
| read alone: ours average 8.3 (21 marked 8, 17 marked 9), their winners 3.7 | higher on 38, level on 2 |

Three things this shows about the judge.

1. **Ordinary contest winners are too low a bar.** Retold, ours were chosen 31 times in 32 against winners that got under 200 votes, and 5 times in 8 against winners that got 200 or more (the three it lost to got 638, 766 and 4,737 votes). A story of ours has to be set against the stories that won big, or the judge says yes to everything.
2. **The mark out of ten cannot rank our stories among themselves.** 38 of 40 got an 8 or a 9. It was fitted to people's stories, which spread from 1 to 8.
3. **The mark depends on what else is in the batch.** The same 40 winning stories averaged 4.7 when read among people's stories and 3.7 when read among ours; 30 of the 40 went down. A mark is only comparable with marks from batches of the same mix.

What it cannot show: whether readers would agree. The judge is right 82 times in a hundred between two people's stories. Nothing here tests it on a story written by a model, and a judge that is itself a model may favour them. Only a person reading can settle that.

### 2026-11-27: neither judge simply picks the longer story (`uneven-1`)
Our stories run to several times the size of the people's, and every test so far used pairs of about the same size, so this had to be checked. In the data, when one story is two to three times the other's size the longer one won 75% of the time, and 87% when it is three times or more. 105 tuning contests were drawn where one story is at least twice the other's size (`draw --uneven 2`; the longer story won 87, the shorter 18).

| | all 105 | when the longer won (87) | when the shorter won (18) |
|---|---|---|---|
| plain judge | 94 (90%) | 78 | 16 |
| retelling judge | 93 (89%) | 78 | 15 |

Both are better here than on even-sized pairs, and both find the shorter story when it was the one readers chose. The plain judge's `sure` was right 31 times in 31, the retelling judge's 14 in 14.

### 2026-11-27: against the top stories the judge still chooses ours every time (`top-1`, `base-3`)
24 tuning prompts whose top story got 511 to 2,243 votes (`draw --top 500 --any-order`; such a pair is no test of a judge, only a bar for a story of ours). The plain opus writer wrote to each.

| test | ours chosen |
|---|---|
| retold, against the top story (`judge-6`) | 24 of 24 (`sure` 3, `fairly` 20, `toss` 1) |
| retold, against a losing story on the same prompt | 24 of 24 |
| as written, against the top story as posted (plain judge) | 22 of 24 |
| read alone: ours 8.3, the top stories 4.0 | higher on all 24 |

So the 5-in-8 seen in `base-2` against big winners was a small sample. There is no bar in the dataset that a plain model story does not clear by this judge, and so the judge as it stands cannot tell a better writer of ours from a worse one by setting them against people's stories.

Is the judge simply lost among strong stories? No. On the contests already read where the losing story itself got 50 votes or more, the plain judge was right 51 times in 61 (84%).

That leaves two readings, and nothing here can choose between them: a plain model story really is what those readers would have voted for over their own best, or a judge that is a model rates model-made stories above their worth. A reader from another model family (Codex) would be a first outside check, and a person reading a few is the real one.

### 2026-11-27: between two stories of ours the judge has a steady preference (`own-1`)
A second plain opus run wrote to the same 40 prompts (`base-4`). Each prompt's two stories were given to the plain pair judge twice, by different readers, with the order turned round.

- The two readings chose the same story on 34 of the 40 pairs (85%; chance is 20).
- Where the first reading said `fairly` (19 pairs) the second chose the same story all 19 times. Where it said `toss` (21 pairs) the second agreed on 15.
- Neither reading said `sure` once, and neither leaned to the story it read first (19 and 17 of 40).

So the pair judge is the instrument for the writer work: two stories of ours on one prompt, read twice in both orders, and a difference counted only where both readings agree. Whether its preference is the one a person would have is the open question above; that it has one, and holds it, is settled.

### 2026-11-27: what the judge does with two stories of ours (`versus.py between`)
`versus.py between <name> <run-a> <run-b>` now does the two-readings comparison, and `between-score` counts a prompt for a run only where both readings chose its story.

- **It notices a planted fault.** In each of the 34 pairs where two readings had agreed, the story they preferred was cut off 60% of the way through and set against the other story whole (`cut-1`). Both readings then chose the other story on 31, split on 3, and never both chose the cut one.
- **Six readings of the same 40 pairs** (plain judge twice, the fifteen-question judge twice, the three-question judge twice, each pair of readings in opposite orders). The first four: all four chose the same story on 28 pairs, three to one on 8, two each on 4.
- **Two runs of the same writer do not come out level.** `base-2` and `base-4` are the same plain writer on the same prompts. Counting only prompts where both readings agree, the three pairs of readings gave 13 to 21, 10 to 22 and 11 to 18. The judge is not wavering: one run happened to write the better story on more of these prompts. So on 40 prompts a lead of that size means nothing. A way of writing has to beat plain by more than plain beats itself, or be tried on more prompts.
- **What its choice goes with, among ours** (fifteen-question judge, 80 readings): the chosen story more often had the turn (37 to 2), the ending that pays off (37 to 2), an idea of its own (20 to 0), a premise that builds (15 to 1). His three questions hardly separate two of ours when asked of each story alone: follow 2 to 1, heart 7 to 5, laugh 16 to 12, with "the same" 77, 68 and 52 times in 80, because nearly every story of ours gets a yes.
- **The writer model against opus** (`fable-opus`, the 13 prompts the writer model finished before its quota ran out): both readings chose opus's story on 9, the writer model's on 0, and split on 4.

### 2026-11-27: his three questions asked between the two stories (`judge-7`)
Asked of each story alone, "could I follow it, does it have heart, did I laugh" get the same answer for both stories most of the time. `judge/judge-7.md` asks them between the two: which was easier to follow, which did you care more in, which made you laugh more. Then it chooses.

On the 152 `tune-1` contests:

| | the readers' story was the one named | the other | same |
|---|---|---|---|
| easier to follow | 122 | 29 | 1 |
| more heart | 93 | 37 | 22 |
| more laughs | 95 | 45 | 12 |

- Easier to follow, on its own, picks the readers' story 81 times in a hundred, as well as the judge's whole verdict does. Heart 72, laughs 68.
- Where the answers that differ all name one story (85 contests) it is the readers' story 75 times (88%).
- Its own choice: 120 of 152 (79%), `sure` 40 of 41. Not better than the plain judge's 123, not worse beyond chance.

On the 40 pairs of our own stories, read twice in opposite orders: where both readings named a story, they named the same one for laughs 33 times in 37, for heart 27 in 39, for follow 19 in 27. So between two of ours it can say which is funnier and hold to it; which has more heart and which is easier to follow it says less steadily.

`judge-7` is the reading to use when two of ours are compared and his three questions are wanted in the answer.

### 2026-11-27: planted faults: do the three answers find a story with the jokes taken out, or the heart? (`versus.py edit`)
An editor made two copies of each of the 40 `base-2` stories: one with nothing funny left in it (`judge/fault-nojokes.md`), one that gives no reason to care about anyone (`judge/fault-noheart.md`), with the events, the order and the ending kept. `judge-7` then read each copy twice in opposite orders, against the story it was made from and against the other plain run's story on the same prompt (`base-4`).

Each story against its own damaged copy, 40 pairs each. The count is where both readings named the whole story; the copy was never named by both.

| the copy | chose the whole story | named it funnier | named it for heart | named it easier to follow |
|---|---|---|---|---|
| jokes taken out (`nj-0`) | 40 | 39 | 17 | 2 |
| heart taken out (`nh-0`) | 40 | 25 | 40 | 4 |

Against a different story, 40 prompts each, as `base-2` side to `base-4` side (the rest are prompts where the two readings differed or said same):

| `base-2` as | chosen | easier to follow | more heart | more laughs |
|---|---|---|---|---|
| written, first reading (`own-3`) | 11 to 18 | 7 to 12 | 9 to 18 | 10 to 23 |
| written, read again by new readers (`own-3b`) | 11 to 19 | 8 to 11 | 9 to 20 | 13 to 15 |
| jokes taken out (`nj-1`) | 6 to 28 | 10 to 13 | 12 to 21 | 4 to 28 |
| heart taken out (`nh-1`) | 8 to 24 | 10 to 9 | 6 to 27 | 13 to 19 |

- **Each question finds its own fault.** Beside the whole story, the copy without jokes is named the less funny one 39 times in 40 and the copy without heart the one with less heart 40 in 40. Against a different story the laugh count goes from 10 to 23 (or 13 to 15) to 4 to 28, and the heart count from 9 to 18 to 6 to 27.
- **The questions do not bleed into each other when the stories are different.** Taking the jokes out left the heart answers where they were (12 to 21 against 9 to 18 and 9 to 20); taking the heart out left the laugh answers where they were. Easier to follow did not move for either, as it should not: both copies kept every event. Only beside its own copy does the whole story also get some of the other question (25 of 40 named funnier when it was the heart that went, 17 named for heart when it was the jokes), and some of that is true, since a line can be both.
- **A second reading gives the same totals from different prompts.** Read again by new readers, the two plain runs came out 11 to 19 after 11 to 18, and heart 9 to 20 after 9 to 18, yet 13 of the 40 prompts changed place (7 one way, 6 the other). The laugh total was the least steady (10 to 23, then 13 to 15). So a total can be trusted to within a prompt or two for choice and heart, a single prompt's verdict cannot, and what makes two runs of one writer differ is which stories it happened to write, not who read them. More prompts cure that; more readings do not.
- **The choice is made mostly on something else.** With every joke gone from every story the choice moved from 11 to 18 only as far as 6 to 28, and with all the heart gone to 8 to 24. Counted prompt by prompt against either plain reading, 14 or 15 prompts moved away from the damaged story and 1 to 3 toward it (jokes), 9 or 10 away and 1 toward (heart), where a re-reading alone moves 6 or 7 each way. Among two different stories of ours the judge chooses mainly by what happens (the turn, the ending, the angle; see the entry on `base-2`), and laughs and heart are the smaller part. A change to the writer smaller than "no jokes at all" will not show in the choice on 40 prompts. It will show sooner in the count for its own question.
- **A story against its own revision is where the judge is sharpest:** 40 of 40 twice, 23 and 19 of them `sure` in the first reading.

What this changes in use: when a writer change is a revision of the same story, compare the story with its revision. When it is a different way of writing from the start, read the count for the question the change was aimed at beside the choice, and use more prompts rather than more readings.

### 2026-11-27: a reader who keeps count (`reader-notes.md`)
The mark out of ten cannot tell our stories apart, and yes-or-no questions give both stories the same answer. `judge/reader-notes.md` has a reader go through one story once and count four things that happened to it: places it was lost, stretches where its attention drifted, places it laughed or smiled, places it felt something for someone. Each place has to be listed, and the totals are the number of lines. Then the same mark out of ten.

On the 152 `tune-1` contests, each story read alone:

| | readers' story | other story | which way the readers' story differs | right where they differ |
|---|---|---|---|---|
| lost | 1.02 | 1.80 | fewer in 79, more in 28, level 45 | 74% |
| drift | 0.49 | 0.84 | fewer in 62, more in 21, level 69 | 75% |
| laugh | 1.64 | 1.09 | more in 69, fewer in 36, level 47 | 66% |
| care | 0.83 | 0.61 | more in 53, fewer in 30, level 69 | 64% |
| the mark | 5.05 | 3.91 | higher in 96, lower in 29, level 27 | 77% |

- Laughs and cares less the places lost and drifted picks the readers' story 107 times, the other 28, level 17: 79% where it chooses, and 76% with a level counted as half. The mark alone is 72% on that count, the earlier solo reader's mark 71%.
- **On a second set the mark did as well, so the counts are its equal and not its better.** That sum was picked on `tune-1`, so it was run again on the 150 `study-2` contests: counts 109 right, 28 wrong, 13 level (77% with level as half); the same reader's mark 110, 18, 22 (81%); the earlier solo reader's mark 104, 23, 23 (77%). Over both sets, 302 contests: the counts 216 right, 56 wrong, 30 level; the mark 206, 47, 49; each 76% with level as half, and each right about four times in five where it chooses. Used together, the mark first and the counts to settle a level, they are right 230 times, wrong 61 and level 11 (78%), where the earlier solo reader was right 200, wrong 54 and level 48 (74%). The gain is that it now chooses nearly every time.
- It adds nothing to the pair judge: used to settle the pair judge's tosses it gives 121 of 152 against 123. Where the counts and the pair judge name the same story they are right 99 times in 114 on `tune-1` and 101 in 115 on `study-2` (87% and 88%); where they differ the pair judge is right 13 and 14 times and the counts 8 and 8.

On our own stories (`notes-1`: the two plain runs and the two damaged copies of `base-2`, 160 stories mixed and unnamed):

| | lost | drift | laugh | care | the mark |
|---|---|---|---|---|---|
| `base-2` | 0.28 | 0.12 | 5.65 | 4.38 | 8.28 |
| `base-4` | 0.20 | 0.23 | 5.45 | 4.70 | 8.45 |
| `base-2` with the jokes taken out | 0.35 | 0.15 | 3.95 | 4.83 | 8.25 |
| `base-2` with the heart taken out | 0.50 | 0.07 | 5.38 | 3.90 | 8.12 |

- **Read alone, a damaged story is hardly noticed.** With every joke taken out the reader still counted 3.95 laughs a story (fewer than the whole story in 29 prompts of 40, more in 5) and gave the same mark, 8.25 against 8.28. With the heart taken out it still counted 3.90 cares (fewer in 17, more in 7) and marked it 8.12. Beside the whole story, the pair judge found the same damage 40 times in 40. A reader with one story in front of it reports what the events could make funny or moving; it takes the other story to show what is missing. This is the plainest evidence yet that our stories have to be judged in pairs.
- **Our stories are much longer than the people's, so the counts are compared for each thousand words.** The people's stories here run about 550 words and ours about 2,800.

| for each thousand words | lost | drift | laugh | care |
|---|---|---|---|---|
| people's stories the readers chose | 1.88 | 0.71 | 3.11 | 1.40 |
| people's stories they passed over | 3.32 | 1.40 | 2.00 | 0.93 |
| ours (`base-2`) | 0.11 | 0.05 | 2.19 | 1.59 |
| ours (`base-4`) | 0.07 | 0.08 | 1.95 | 1.66 |

- By this reader ours are far easier to follow than anything in the contests and give as much to care about as the stories readers chose, but they are **no funnier, line for line, than the stories readers passed over**. It is the first measure on which the judge does not simply put ours on top. It carries two cautions: a short story packs its jokes closer, and a reader of the same family as the writer may follow that writer more easily than a person would.

The counting reader is kept for two uses: on people's stories as the solo reading (its mark, with its counts to settle a level), and on ours for its count and list of the places a reader was lost or drifted, which a writer can act on. It is not a way to rank our stories.

### 2026-11-27: the third planted fault, a copy that is harder to follow (`fault-nofollow.md`)
The same test for the first thing he asked for. An editor took out of each `base-2` story what tells the reader who someone is, where and when a scene is, and what a term means, and kept the events, the jokes, the feelings and the ending.

| | chosen | easier to follow | more heart | more laughs |
|---|---|---|---|---|
| the whole story beside its own copy (`nf-0`), times the whole story was named, of 40 | 40 | 40 | 38 | 18 |
| the copy against `base-4` (`nf-1`), copy to `base-4` | 6 to 26 | 3 to 25 | 10 to 24 | 10 to 21 |
| for comparison, `base-2` as written against `base-4` | 11 to 18, 11 to 19 | 7 to 12, 8 to 11 | 9 to 18, 9 to 20 | 10 to 23, 13 to 15 |

- The follow question finds it 40 times in 40 beside the whole story, and against a different story moves from about 7 to 12 to 3 to 25. Laughs do not move. Heart goes with it beside the whole story (38 of 40): a reader who cannot tell who is who does not come to care about them.
- **The counting reader finds this one on its own.** Read alone, the copies had 1.32 places lost a story against 0.28 for the whole stories: more in 26 prompts of 40, fewer in 1. That is unlike the jokes and the heart, which a reader of one story hardly missed. The mark still did not move: 8.12 against 8.28. So the mark out of ten does not fall when one of our stories gets harder to follow, and the count of places lost does.
- **The counts hold from one reading to the next.** `base-4` read a second time by other readers, in other company: lost 0.20 and 0.20 a story, laughs 5.45 and 5.33, cares 4.70 and 4.67, the mark 8.45 and 8.47. Story by story the laugh and care counts agree well (correlation 0.77 and 0.81); lost and drift are too rare in our stories to agree story by story, and are steady only as a run's average.

All three of his questions now have the same result. Beside the whole story, the damaged copy is caught every time (39, 40 and 40 of 40) and the whole story is chosen every time (40, 40, 40). Against a different story the choice falls from 11 to 18 to 6 to 28, 8 to 24 and 6 to 26. Read alone, only the loss of clarity shows.

### 2026-11-27: the one story he judged himself, and the rule it gives (`jamie-1`, `contests.py three`)
There is one story on which his own verdict is on record. In `stories/what-the-town-owed-her/prompt.md`, dated 26 November, on the story the old pipeline finished that day: "i read the story and its not very good; its confusing and didn't really following along". Earlier he had asked for the original version of the same story to be restored. Five versions of it are in Git history: the original (`32bfb101`), a dialogue rewrite (`f31d7ac2`), the restored one (`cf0087cb`), a later dialogue revision (`5543fcb4`) and the pipeline's final (`d025441f`), the one he called confusing. They were copied to `tmp/history/` in his repo, which Git ignores, and read here. Nothing was written from his prompt.

**Read alone by the counting reader**, each version three times, each among five of our plain stories:

| | places lost | drifted | laughs | cares | the mark |
|---|---|---|---|---|---|
| the five versions of his story | 2 to 6, about 4 | 1 to 4 | 0 to 5 | 2 to 6 | 5 to 7 |
| the final, which he found confusing | 5, 2, 4 | 2, 4, 1 | 5, 2, 4 | 4, 2, 5 | 6, 5, 7 |
| our plain stories read beside them (75) | 0.29 | 0.13 | 5.00 | 4.41 | 8.35 |

So the reader gets lost in the story he could not follow about four times, and hardly ever in our plain stories, and marks it 5 to 7 where it marks those 8 and 9. This comparison tested one story. Both its count of places lost and its mark reflected Jamie’s objection. Other personal verdicts were recovered later. [Feedback record](evaluations/top1-2026-11-27/personal/feedback.json)

**Read in pairs by `judge-7`**, each pair six times, three in each order:

| | chosen | easier to follow | more heart | more laughs |
|---|---|---|---|---|
| the final against the original | the final 6 of 6 | the original 6 of 6 | the final 6 | the final 6 |
| the final against the restored | the final 6 of 6 | the restored 6 of 6 | the final 6 | the final 6 |
| the final against the revised | the final 6 of 6 | the revised 6 of 6 | the final 6 | the final 6 |
| the original against the rewrite | the original 5 of 6 | the original 6 of 6 | the rewrite 4 | the rewrite 6 |

Eighteen times in eighteen the judge said the final was the harder story to follow, and eighteen times in eighteen it chose the final anyway, for its heart and its laughs. He never set the versions side by side, so this does not show the choice was wrong. It shows the judge will choose a story it has just said is harder to follow, and that the story it did that with is one he sent back for exactly that.

**What the votes say about such a choice** (`contests.py three`, the 152 `tune-1` and the 150 `study-2` contests, the second run after the question was asked):

| | `tune-1` | `study-2` | both |
|---|---|---|---|
| `judge-7`'s choice right | 120 of 152 | 123 of 150 | 243 of 302 (80%) |
| it chose the story it found easier to follow | 106 of 122 | 108 of 125 | 214 of 247 (87%) |
| it chose the story it found harder to follow | 13 of 29 | 15 of 25 | 28 of 54 (52%) |
| `sure`, which is always for the easier one | 40 of 41 | 45 of 47 | 85 of 88 (97%) |
| the easier-to-follow story, whatever it chose | 122 of 151 | 118 of 150 | 240 of 301 (80%) |

- When the judge chooses the story it found harder to follow, it is right about half the time. That choice is a coin toss by the readers' votes, and by his one verdict it is wrong.
- When it chooses the easier one it is right 87 times in a hundred, on four contests in five. It is never `sure` about the harder one.
- Over both sets, with all three answers naming the chosen story it is right 103 times in 115 (90%); with two, 114 in 140 (81%); with one, 24 in 45 (53%).

**The rule.** A choice stands only where the chosen story is not the one found harder to follow. `versus.py between-score` now counts wins in three tiers: neither reading found the chosen story the harder to follow (stands), one did (doubtful), both did (no win). On the planted fault this is the sharpest count there is: the copies made harder to follow have 0 wins that stand against `base-4`'s 21, where `base-2` as written has 6 against 10 and 6 against 12.

Between two of our own plain stories the judge chooses the one found harder to follow, by one reading or both, in 13 of 29 agreed prompts and in 12 of 30 on the second reading. Those are the prompts where its preference is least to be trusted for him.

### 2026-11-27: four more questions, from his own earlier words (`judge-8`)
His directions on earlier stories are in Git history, in `taste.md` at `ea0130fe` under "In his words". Besides the three he asked for this week they ask for size ("why do bunch of stories dissolve to simple household tasks", "it should be something more grand"), danger, cost and a payoff ("what dose it cost?", "all this needs a payout at the cilmax"), the prompt read as it was meant ("i feels like the writers not understanding the goal of the [WP]"), and dialogue that makes sense ("like other AIs your dialog dose not make sense"). `judge/judge-8.md` is `judge-7` with four more questions answered by naming a story: **talk**, **size**, **payoff**, **prompt**. Nothing else is told to it.

How often the story each answer names is the readers' story, where it names one:

| | `tune-1` | `study-2` | both |
|---|---|---|---|
| its choice | 127 of 152 | 124 of 150 | 251 of 302 (83%) |
| easier to follow | 122 of 150 | 119 of 149 | 81% |
| the bigger payoff | 116 of 151 | 124 of 150 | 80% |
| more of the prompt | 106 of 147 | 120 of 148 | 77% |
| more heart | 84 of 123 | 94 of 123 | 72% |
| talk that makes sense | 89 of 127 | 84 of 123 | 69% |
| more laughs | 94 of 136 | 81 of 126 | 67% |
| the bigger story | 82 of 148 | 77 of 136 | 56% |

- **Its choice is as good as any version's**, 251 of 302 against the plain reader's 249 and `judge-7`'s 243. That is no more than chance apart: the questions cost nothing. (On the fresh contests below the plain reader was the one ahead, 113 to 106, and over all 435 the two are level.)
- **Payoff and the prompt are worth as much as follow.** The readers' story is the one that pays off 80 times in a hundred and the one that gives more of the prompt 77.
- **The readers do not vote for the bigger story.** Size is right 56 times in a hundred, barely better than a coin. What he asks for there, the site's readers do not reward, so nothing fitted to the votes will push a story toward it. It has to be read as its own count.
- The follow rule holds here too: it chose the easier-to-follow story 256 times and was right 223 (87%); the harder one 43 times and was right 25 (58%).

On our two plain runs (`own-8`, 40 prompts, two readings): chosen 11 to 17, as before. Both readings named the same story for payoff on 31 prompts, heart 30, laughs 27, the prompt 24, talk 24, size 23, and for follow on only 6: to this judge our plain stories are all about as easy to follow as each other.

On his own story (`jamie-1`, six readings a pair): against the original and against the restored version, the pipeline's final was named for heart, laughs, talk, size, payoff and the prompt 12 times in 12, and for follow never. It was chosen 12 times in 12. So the story he sent back was, to the judge, the better one in six ways and the worse in one, and the one was the one that mattered to him. The original against its dialogue rewrite: the judge chose the original 6 times in 6, which is what he asked to have restored, and said the rewrite's talk made more sense 6 times in 6, which fits his saying the original's dialogue was its main fault.

`judge-8` is the judge to use between two stories from here on, read with the follow rule.

### 2026-11-27: a fresh test, set before it is run (`fresh-1`)
The sealed contests were used once, on the fifteen-question judge. Since then `tune-1` and `study-2` have been read many times, and the follow rule was noticed on the first and checked on the second. So what is now in use is tested once on contests from a part of the collection that has never been opened: part 1 of five, built by `dataset/build.py --shards 1` into a folder outside the repository, contests drawn by the same rules, one to a prompt, stories about the same size.

What is tested, and the mark each has to reach, written here before any of it is read:

| | on `tune-1` and `study-2` | has to reach |
|---|---|---|
| `judge-8`, its choice | 83% | 78% |
| `judge-8`, when it says `sure` | 97% | 90% |
| `judge-8`, when it chose the easier-to-follow story | 87% | 82% |
| ... and that is higher than when it chose the harder one by | 29 points | 15 points |
| the counting reader alone: its mark, with its counts to settle a level | 230 right of 302 (76%) | 70% right |
| the plain reader, for comparison | 82% | no mark: it is the yardstick |

It is run once. Nothing is changed after it on the strength of what it shows, and whatever it shows goes in the README in place of the figures above.

The draw gave 136 contests, one to a prompt, from the 786 prompts of the fresh part's own sealed third. Three were set aside before anything was read, because the same prompt text had also been posted in the first part. 133 count.

### 2026-11-27: the fresh test, run once (`fresh-1`)
133 contests from part 1 of the collection, which nothing here had read before.

| | had to reach | got | |
|---|---|---|---|
| `judge-8`, its choice | 78% | 106 of 133 (80%) | passed |
| `judge-8`, when it said `sure` | 90% | 39 of 40 (98%) | passed |
| `judge-8`, when it chose the easier-to-follow story | 82% | 86 of 104 (83%) | passed |
| ... higher than when it chose the harder one (16 of 25, 64%) by | 15 points | 19 points | passed |
| the counting reader alone: its mark, with its counts to settle a level | 70% right | 96 right, 32 wrong, 5 level (72%) | passed |
| the plain reader, the yardstick | | 113 of 133 (85%) | |

All five marks were reached. What the test shows beyond them:

- **The plain reader chose better than `judge-8` here**, 113 to 106. Over all 435 contests read by both (`tune-1`, `study-2`, `fresh-1`) the plain reader is right 362 times and `judge-8` 357, and they name the same story 406 times. So the seven questions do not make the choice better. They make it say more: which story for each question, and whether the choice went against the easier one to follow.
- **Where the two readers name the same story they are right 345 times in 406 (85%)**, the same on each of the three sets. Where they differ, the plain reader is right 17 times in 29.
- **`sure` holds**: 39 of 40 here, 129 of 132 over the three sets. `fairly` is right 184 times in 229 (80%). `toss` is no verdict: 11 of 24 here, 44 of 74 over the three.
- **The follow rule holds, less sharply than on the first two sets.** Choosing the easier story to follow: 309 right of 360 over the three sets (86%). Choosing the harder: 41 of 68 (60%). That is better than the coin it looked like on the first two sets, and still far the weaker choice.
- All three of follow, heart and laughs naming the chosen story: 40 right of 41 here, 126 of 138 over the three sets (91%).
- The answers against the votes, over all 435: follow 79%, payoff 79%, the prompt 76%, heart 75%, talk 70%, laughs 67%, size 59%. Size was 64% here, so the bigger story does a little better than a coin, and is still the question the readers reward least.
- The counting reader alone: its mark with its counts to settle a level is right 326 times in 435 over the three sets (75%).

Nothing is changed on the strength of this. `judge-8` stays the judge between two stories because of what it reports, with the plain reader (`judge-0.md`) beside it when only the choice is wanted.

### 2026-11-27: two more planted faults, for talk and for size (`fault-talk.md`, `fault-small.md`)
The same test as for jokes, heart and follow, for two of the four added questions. An editor made a copy of each `base-2` story in which the dialogue makes less sense (people answer sideways, leave out what they mean, sound alike) with nothing outside the dialogue touched, and another in which less is at stake (danger becomes bother, nothing costs anyone much) with the people, scenes and length kept. `judge-8` read each beside the whole story, twice.

Times in 40 that both readings named the whole story:

| the copy | chosen | follow | heart | laughs | talk | size | payoff | prompt |
|---|---|---|---|---|---|---|---|---|
| talk makes less sense (`tk-0`) | 40 | 40 | 39 | 36 | 39 | 1 | 40 | 39 |
| a smaller story (`sm-0`) | 40 | 4 | 39 | 4 | 20 | 40 | 39 | 37 |

- **Both faults are caught every time**: the whole story chosen 40 times in 40, and talk and size naming it 39 and 40 times.
- **Size is its own question.** Making the story smaller left follow and laughs level (4 and 4; the smaller copy was named funnier 8 times) and moved heart, payoff and the prompt, which is as it should be: when nothing is at stake there is less to care about and less to pay off. Spoiling the talk left size level (1 in 40).
- **Talk is not a question apart.** When the dialogue stops making sense the story is also harder to follow (40), has less heart (39), fewer laughs (36), less payoff (40) and less of the prompt (39). In these stories nearly everything is carried by what people say, which fits his naming dialogue as the fault he met most.

All five planted faults (jokes, heart, follow, talk, size) are now caught beside the whole story between 39 and 40 times in 40, and the whole story is chosen 200 times in 200.

Against a different story, the other plain run's on the same prompt (`sm-1`, `tk-1`), with the earlier three for comparison. Each line is the `base-2` side to the `base-4` side, where both readings agree:

| `base-2` as | chosen | the fault's own question |
|---|---|---|
| written | 11 to 18, 11 to 19, 11 to 17 | |
| jokes taken out | 6 to 28 | laughs 4 to 28 |
| heart taken out | 8 to 24 | heart 6 to 27 |
| harder to follow | 6 to 26 | follow 3 to 25 |
| a smaller story | 6 to 27 | size 4 to 27 |
| talk that makes less sense | 0 to 40 | talk 0 to 40 |

- **Talk that does not make sense is the fault the judge punishes hardest by far.** Every one of the 40 copies lost to a different story on the same prompt, 34 of them with a `sure`, where the other four faults each cost about five wins in eleven. It is also the fault he has named most often.
- A smaller story loses about as much as one with the jokes or the heart gone. So although the site's readers hardly vote for the bigger story, the judge does choose against a story whose stakes have been shrunk, because heart, payoff and the prompt go with them (heart 3 to 28, payoff 6 to 24).
- On size itself, the two plain runs as written are level (10 to 13 in `own-8`), and the shrunk copies are named the smaller 27 times to 4.


## 27 November 2026: the first writer who is told what he wants (`wants-1`), and what it shows about the judge

The plain writer is told only to write the story it would post in reply. `versus.py prompts --brief <file>` now adds a paragraph to that. The first paragraph tried is his seven wants and nothing else (`tmp/writer/briefs/wants-1.md`):

> The reader these stories are for has said what he wants from one. He wants to be able to read it and make sense of it and follow along. He wants it to have heart. He wants it to make him laugh. He wants what people say to each other to make sense. He wants it to be about something big, with real danger and something that costs, and not a household errand. He wants it to build to a payoff. And he wants what the prompt promises.

Same writer (opus), same 40 prompts as `base-2` and `base-4`. Each pairing was read twice by the seven-question judge and twice by the plain reader, who is asked nothing but which story the readers preferred. Counts are prompts where both readings chose that side.

| | seven questions (`judge-8`) | plain reader (`judge-0`) |
|---|---|---|
| `base-2` against `base-4`, the two plain runs | 11 to 17, split 12 (`own-8`) | 12 to 13, split 15 (`own-0`) |
| `wants-1` against `base-4` | 27 to 8, split 5 (`want-4`) | 19 to 12, split 9 (`want-4p`) |
| `wants-1` against `base-2` | 30 to 5, split 5 (`want-2`) | 25 to 10, split 5 (`want-2p`) |
| `wants-1` against both | **57 to 13** | **44 to 22** |

His questions, `wants-1` to the plain run, both pairings added (80 pairs):

| | `wants-1` | plain | not agreed or same |
|---|---|---|---|
| the bigger story | 79 | 0 | 1 |
| the bigger payoff | 63 | 7 | 10 |
| more heart | 61 | 5 | 14 |
| talk that makes sense | 47 | 14 | 19 |
| more laughs | 47 | 22 | 11 |
| more of the prompt | 27 | 26 | 27 |
| easier to follow | 8 | 16 | 56 |

Wins that stand (neither reading found the chosen story the harder to follow): 33 to 12. Doubtful (one reading did): 21 to 0. No win (both did): 3 to 1.

- **It is the first change to the writer that any reader notices.** The plain reader, who is not told his questions and who matches the site's votes as well as anything here, chose the told writer 44 times to 22, where it could not separate the two plain runs at all (12 to 13).
- **The seven-question judge overstates it.** On the same pairs it says 57 to 13. Its choice comes after it has answered his seven questions, the writer was told the same seven, and the choice follows the answers. Single readings of the two judges name the same story 130 times in 160 here, and 61 in 80 on the two plain runs. So where the writer has been told what the judge asks, the plain reader's count is the verdict and the seven answers are the description of what changed.
- **What changed is what he asked for, except the first thing.** The told writer's stories are bigger every time, with more payoff, more heart, better talk and more laughs. They are not easier to follow (8 to 16 against) and give no more of the prompt (27 to 26). Of its 57 wins under the seven questions, 24 are ones where a reading found it the harder story to follow. Follow is his first want and the fault he found in the one story he sent back, so the next brief has to keep these gains without that.
- Size is not the reason. The told writer's stories are longer (3,596 words a story against 2,792 and 2,713), but in the 14 pairs where the two are within a tenth in size it won 10 to 1, and between the two plain runs a reading chooses the longer story only 54 to 61 times in a hundred.
- Read one at a time with the counts (`notes-3`, the 80 stories of `base-4` and `wants-1` mixed): places lost 0.12 and 0.20 a story, laughs 4.97 and 6.15, cares 3.98 and 5.42, mark 8.22 and 8.62 (higher in 18 prompts, lower in 4). By the thousand words the two are level: laughs 1.78 and 1.71, cares 1.43 and 1.51. A reading alone sees a longer story with as much in each page, and does not see that it is a bigger one.

## 27 November 2026: following along put first in the brief (`wants-2`), and the told writer run twice (`wants-1b`)

Two more runs on the same 40 prompts. `wants-1b` is the `wants-1` brief again, word for word. `wants-2` is the same seven wants with following along moved to the front and spelled out (`tmp/writer/briefs/wants-2.md`):

> The reader these stories are for has said what he wants from one. Before anything else he wants to be able to read it once and make sense of it and follow along; the last story he was given he found confusing. So he should always know who is speaking, where they are and what is happening, with no line he has to read twice. He wants what people say to each other to make sense. He wants it to have heart. He wants it to make him laugh. He wants it to be about something big, with real danger and something that costs, and not a household errand. He wants it to build to a payoff. And he wants what the prompt promises.

Stories average 3,596 words (`wants-1`), 3,352 (`wants-1b`) and 3,343 (`wants-2`).

| | seven questions (`judge-8`) | plain reader (`judge-0`) |
|---|---|---|
| `wants-1b` against `wants-1`, the same brief twice | | 13 to 13, split 14 (`w1b-0`) |
| `wants-2` against `wants-1` | 13 to 20, split 7 (`w2-8`) | 14 to 19, split 7 (`w2-0`) |
| `wants-2` against `wants-1b` | 8 to 17, split 15 (`w2b-8`) | 8 to 15, split 17 (`w2b-0`) |
| `wants-2` against both | 21 to 37 | 22 to 34 |

His questions, `wants-2` to the two `wants-1` runs (80 pairs): easier to follow 14 to 3 (63 not agreed or same); more laughs 29 to 32; more heart 26 to 37; the bigger story 17 to 25; more of the prompt 15 to 22; the bigger payoff 23 to 38; talk that makes sense 17 to 38. Wins that stand: 20 to 25. Doubtful: 1 to 10. No win: 0 to 2.

- **The plain reader has no lean from run to run.** The same brief written twice came out 13 to 13, as the two plain runs did (12 to 13). So its 44 to 22 for the told writer over the plain one was the brief.
- **Putting following along first bought a little of it and paid for it everywhere else.** Where the readings could tell the two apart on follow at all it was the follow-first story 14 times to 3, but in 63 pairs of 80 they could not. The same stories lost on talk, payoff and heart, and the plain reader chose the other brief's story 34 times to 22. Counted his way, with a win standing only where the story was not the harder to follow, the two briefs are level (20 to 25). `wants-2` is not kept.
- **A sentence in the brief moves a story along one want at the cost of another.** The first brief made the stories bigger and no clearer; this one made them a little clearer and smaller. Getting both needs something other than a longer brief: a second pass on a finished story that repairs only the places a reader lost the thread, set against the story it came from (the comparison this judge is surest on), or several stories to a prompt with the judge choosing.

## 27 November 2026: the last two planted faults, payoff and the prompt (`fault-payoff.md`, `fault-prompt.md`)

Copies of the 40 `base-2` stories with the ending changed so it no longer pays off what the story built (`base-2-payoff`, sizes 0.93 to 1.04 of the original), and copies changed so the story is no longer the one the prompt promises (`base-2-prompt`, 0.81 to 1.11). Each copy beside the whole story, read twice with `judge-8`. Times in 40 both readings named the whole story:

| | chosen | follow | heart | laughs | talk | size | payoff | prompt |
|---|---|---|---|---|---|---|---|---|
| ending that does not pay off (`py-0`) | 40 | 1 | 40 | 19 | 29 | 28 | **40** | 30 |
| less of the prompt (`pr-0`) | 39 | 13 | 16 | 18 | 10 | 26 | 32 | **40** |

- Each is caught by its own question 40 times in 40. That makes seven faults planted, one for each of his questions, and each question names the whole story 39 or 40 times in 40 for its own fault. The whole story was chosen 279 times in 280; the other was a split.
- A lost ending takes the heart with it every time (40 of 40) and most of the size, the talk and the prompt. It leaves follow alone (1 of 40), as it should: the copy is no harder to read.
- A story that leaves its prompt loses on payoff (32) and size (26) as well, and is found a little harder to follow (13). The copy could not keep everything else the same, so this one is the least clean of the seven.

Against the other plain run's story on the same prompt (`py-1`, `pr-1`), all seven now, the `base-2` side to the `base-4` side where both readings agree:

| `base-2` as | chosen | the fault's own question |
|---|---|---|
| written | 11 to 17, 11 to 18, 11 to 19 | |
| jokes taken out | 6 to 28 | laughs 4 to 28 |
| heart taken out | 8 to 24 | heart 6 to 27 |
| harder to follow | 6 to 26 | follow 3 to 25 |
| a smaller story | 6 to 27 | size 4 to 27 |
| an ending that does not pay off | 2 to 35 | payoff 1 to 38 |
| less of the prompt | 1 to 37 | prompt 1 to 38 |
| talk that makes less sense | 0 to 40 | talk 0 to 40 |

What the judge punishes, hardest first: dialogue that does not make sense, a story that is not what the prompt promised, an ending that does not pay off, and then, a long way behind and about level with each other, a story with no jokes, no heart, less clarity or smaller stakes.

## 27 November 2026: three stories to a prompt and the judge choosing (`best-3`)

The `wants-1` brief was run four times on the same 40 prompts (`wants-1`, `wants-1b`, `wants-1c`, `wants-1d`). The first three were set against each other in pairs, each pair read twice by the plain reader (`w1b-0`, `sel-13`, `sel-23`), so every story had four readings. `versus.py pick best-3 w1b-0 sel-13 sel-23` took the story on each prompt that won the most of its four (dice where two tied). The fourth run took no part in the choosing. The picked stories were then set against the fourth run's, read by new readers.

The three runs against each other, plain reader: 13 to 13, 13 to 16, 16 to 14. No run is better than another. The picked story had won all four of its readings on 20 prompts, three on 19, two on 1; 12 prompts were settled by dice. 11 came from `wants-1`, 17 from `wants-1b`, 12 from `wants-1c`.

| `best-3` against `wants-1d` | picked story | single story | split |
|---|---|---|---|
| plain reader (`b3-0`) | **20** | 8 | 12 |
| seven questions (`b3-8`) | **21** | 9 | 10 |

By how the story was picked:

| the picked story had won | plain reader | seven questions |
|---|---|---|
| all four of its readings (20 prompts) | 15 to 2, split 3 | 14 to 2, split 4 |
| three of four (19 prompts) | 5 to 6, split 8 | 7 to 6, split 6 |

His questions (`b3-8`), picked story to single story: easier to follow 7 to 2; more of the prompt 14 to 6; the bigger payoff 17 to 8; more heart 20 to 10; talk 12 to 9; the bigger story 18 to 13; more laughs 13 to 18. Wins that stand 17 to 8.

- **The judge can choose.** A story it picked from three beats a story written the same way by the same writer 20 times to 8, by readers who took no part in the picking, where one run against another is level. This is the judge used on our own work and coming out right, as far as readers of its own kind can show it.
- **A choice counts only when it is unanimous.** Where the picked story had won all four readings it beat the single story 15 to 2. Where it had won three of four it did no better than a story taken at random (5 to 6). So the rule for choosing is: all four readings, or write another.
- **Choosing moved the two things the brief could not.** The picked stories are easier to follow (7 to 2) and closer to the prompt (14 to 6), which telling the writer did not get. It did not get more laughs.
- Size plays no part: the picked stories average 3,384 words and the single ones 3,555.

## 27 November 2026: the whole writer on 40 prompts none of it had seen (`p2-best`)

`tune-1` contests `p042` to `p081` (`prompts --skip 40`). Five runs: `p2-a`, `p2-b`, `p2-c` (the `wants-1` brief, to choose among), `p2-d` (the same brief, kept out of the choosing) and `p2-base` (the plain writer). The three were set against each other with the plain reader (`sel2-ab`, `sel2-ac`, `sel2-bc`: 9 to 11, 17 to 13, 15 to 7) and `pick` took the story with the most of its four readings: all four on 17 prompts, three on 20, two on 3; 10 settled by dice. Stories average 2,723 words (`p2-base`), 3,492 (`p2-d`), 3,425 (`p2-best`).

| | plain reader (`judge-0`) | seven questions (`judge-8`) |
|---|---|---|
| told, single story, against the plain writer (`p2x-db-0`) | 21 to 8, split 11 | |
| told and chosen, against the plain writer (`p2x-base-0`, `p2x-base-8`) | **26 to 5**, split 9 | 32 to 1, split 7 |
| told and chosen, against told single (`p2x-d-0`, `p2x-d-8`) | 14 to 9, split 17 | 17 to 12, split 11 |

His questions, chosen story to plain story (`p2x-base-8`): the bigger story 37 to 0; the bigger payoff 32 to 1; more heart 31 to 3; more laughs 26 to 10; talk 19 to 8; more of the prompt 15 to 2; **easier to follow 1 to 6**. Of its 32 wins, 14 stand, 12 are doubtful (one reading found it the harder to follow) and 6 are no win (both did). Chosen story to told single story (`p2x-d-8`): talk 17 to 8; payoff 17 to 13; heart 16 to 15; laughs 15 to 15; size 13 to 13; follow 3 to 4; prompt 8 to 12. Wins that stand 12 to 9.

The two sets of prompts together, plain reader:

| | first 40 | new 40 | together |
|---|---|---|---|
| told single against plain | 19 to 12 and 25 to 10 | 21 to 8 | 65 to 30 |
| chosen against told single | 20 to 8 | 14 to 9 | 34 to 17 |
| the same, where the choice was unanimous | 15 to 2 | 8 to 3 | 23 to 5 |
| the same, where it was three of four | 5 to 6 | 6 to 6 | 11 to 12 |

- **Telling the writer what he wants holds on new prompts**: 21 to 8, as before.
- **Choosing holds, and is smaller than the first set made it look**: 14 to 9 after 20 to 8. Together 34 to 17, and 23 to 5 where the choice was unanimous. The rule that only a unanimous choice counts holds by the plain reader on both sets (three of four is 11 to 12). By the seven questions it held on the first set (14 to 2) and not on this one (5 to 6).
- **Two things said after the first set did not repeat.** The chosen stories were then easier to follow (7 to 2) and closer to the prompt (14 to 6) than a single told story. Here they are neither (3 to 4, 8 to 12). Those were one set's luck and are withdrawn. What repeats is that choosing gets more wins and that its dialogue is better (12 to 9, then 17 to 8).
- **The writer is not yet clear enough for him.** Against the plain writer its stories win 26 to 5 and are bigger, with more heart and payoff, but where the readings can tell the two apart on following along it is the plain story that is easier (1 to 6 here, 8 to 16 on the first set). Counted by his rule, 14 of the 32 wins stand. Following along is his first want and it is the one thing neither the brief nor the choosing has moved.

## 27 November 2026: writing another story until one settles (`challenge`), and repairing the places readers lost the thread (`repair`)

**An editor of the writer's own kind cannot find what to make clearer.** The 40 chosen stories of `p2-best` were given to an editor told to make each one easier to follow on a first read and change nothing else (`tmp/writer/briefs/pass-follow.md`, run `p2-best-clear`). It left 16 exactly as they were and changed the other 24 by one place and four words at the median (three places and 13 words at most). It was not read further. Asked to look for where a reader could lose the thread, the editor finds almost nothing; the places have to come from someone who read the story cold.

**Writing another story.** A fourth and a fifth told story were written on both sets of prompts (`wants-1d`, `wants-1e`; `p2-d`, `p2-e`) and each was read against the best so far, twice, by the plain reader (`b3-0`, `p2x-d-0`, `c4-0`, `p2c4-0`). `versus.py challenge` gives the newcomer the place where it wins both readings. The rule tried: **a prompt is settled once one story has won every reading of its latest contest**, all four in a pick of three or both against a newcomer, and nothing more is written for it (`challenge --keep-settled`).

| | prompts still open | settled at this step | left open |
|---|---|---|---|
| three stories, the pick | 80 | 37 (won all four readings) | 43 |
| a fourth story against the pick | 43 | 23 (the pick held on 11, the fourth took the place on 12) | 20 |
| a fifth against the best so far | 20 | 13 (held on 7, taken on 6) | 7 |

So 73 prompts of 80 are settled within five stories, at 3.8 stories a prompt. How the best-so-far does against a later story that had no part in choosing it, both readings:

| the story | against | won both | lost both | split |
|---|---|---|---|---|
| settled: won all four at three stories (37) | the fourth | 23 | 5 | 9 |
| settled by four stories (55) | the fifth | 33 | 4 | 18 |
| of those, settled by the fourth contest (23) | the fifth | 12 | 3 | 8 |
| not settled: a pick with three of four or fewer (43) | the fourth | 11 | 12 | 20 |
| not settled after four (20) | the fifth | 7 | 6 | 7 |

The 55 are the 23 settled by the fourth contest and the 32 four-of-four picks the fourth did not beat twice; the other 5 lost their place under the first, simpler rule and were not the story the fifth was read against. Under that simpler rule (the newcomer always takes the place it wins twice: `best-4`, `p2-best4`) the best of four beat the fifth 22 to 6 and 22 to 5, 44 to 11 with 25 split, where the pick of three had beaten the fourth 34 to 17.

- **The rule holds at every step.** A settled story beats a fresh one about eight times in nine where the readings agree (33 to 4, 23 to 5). One that is not settled is a coin toss against the next (11 to 12, 7 to 6), every time it has been tried.
- **A story that takes the place by winning both readings is as good as one that kept it** (12 to 3 for the 23 settled at the fourth contest, of which 12 were newcomers).
- This is still the same kind of reader agreeing with itself on new readings of a new opponent. It says the choice is steady, not that it is his.

**Where a cold reader loses the thread in the stories this writer ends with** (`best-5s`, `p2-best5s`: 80 stories, 73 of them settled). The counting reader read them mixed with the plain writer's on the same prompts, unnamed (`notes-5`), and the 80 a second time (`notes-6`).

| | places lost | drifted | laughs | cares | the mark |
|---|---|---|---|---|---|
| chosen stories, first 40 prompts | 0.42 | 0.05 | 6.67 | 5.75 | 8.45 |
| plain stories, first 40 (`base-4`) | 0.20 | 0.15 | 5.40 | 4.58 | 8.20 |
| chosen stories, new 40 | 0.23 | 0.07 | 6.38 | 6.12 | 8.57 |
| plain stories, new 40 (`p2-base`) | 0.17 | 0.12 | 4.55 | 4.85 | 8.22 |
| chosen stories, second reading (80) | 0.30 | 0.16 | 6.19 | 6.10 | 8.43 |

- The chosen stories give a reader more laughs (6.5 a story against 5.0) and more to care about (5.9 against 4.7), and the reader drifts less (0.06 against 0.14). It loses the thread a little more often: one place in a third of them (26 stories of 80, then 24), against 14 of the plain 80. **In 160 readings of the chosen stories no reader lost the thread twice in one story.** In the story he sent back as confusing, readers lost it two to six times.
- **The places are real and can be pointed to.** Of the 80 stories, both readings lost the thread in 15, one in 20, neither in 45; chance would put about 8 in both. In 11 of the 15 the two readers, who saw nothing of each other, named the same place in nearly the same words ("All six are well" after seven were found alive; a joke told "around four a.m., before the crying started" when the crying began at 3:40; fifty-four years where the story's own figures give another sum).
- **What they are.** The commonest is a number, date, age or count that does not agree with another one in the story. Then a rule or device of the story's world that the turn depends on and the reader was not given clearly (who owes the fee, whose stopped time holds, where the circle's price goes), and a line whose speaker or meaning has to be worked out.

**Repairing only those places** (`judge/repair-lost.md`, `versus.py repair`). An editor is given the story and the readers' own notes of where they lost the thread, and told to remove the cause with the smallest change and touch nothing else. 35 stories had a note. Two came back unchanged; the others were changed in one place and seven words at the median (16 places and 78 words at most). The 35 as written and the 35 repaired were then read by two fresh sets of counting readers, mixed and unnamed, never both versions to one reader (`notes-7a`, `notes-7b`).

| the 35 stories | places lost a reading | readings with a place lost, of 70 | stories where a fresh reader lost the thread | where both did | laughs | cares | the mark |
|---|---|---|---|---|---|---|---|
| as written | 0.61 | 42 | 25 | 17 | 6.59 | 6.24 | 8.49 |
| repaired | 0.33 | 21 | 14 | 7 | 6.49 | 6.39 | 8.51 |

- **The repair halves the places lost and costs nothing else.** Laughs, cares and the mark are the same.
- **The stories as written lose a fresh reader as often as they lost the readers who picked them out** (0.61 a reading against 0.71), so these are faults of the story and not one reader's off moment.
- **What the repair does not reach.** Of the 14 repaired stories where a fresh reader still stopped, 6 stop at the same thing as before, and in every one it is the device the story turns on (the Divider's fee, the two stopped clocks, the circle's price, the guest-and-host logic, the two loops, a miscounted list): the paragraph was made clearer and readers still had to work it through. The other 8 are places in the story as written that the first two readers passed and a later one stopped at (in one, "fourteen years" against "eleven years", both later readers did), so two readings do not find every such place. A fault in a number is mended by an editor. A device that is hard to hold in the head is the writer's choice and wants a simpler device or the story told so it is shown working before it matters.

## 27 November 2026: a checker for facts that disagree, and the repair given both lists (`check-figures.md`)

Readers stop at a figure that does not agree only some of the time, so a second instrument looks for nothing else. `judge/check-figures.md` has a checker go through a story keeping a list of every checkable fact (counts, ages, dates, times, durations, names, who is where, what came first) and report each place where two lines cannot both be true. It is dealt with `versus.py alone`, which keeps it blind to which run a story is from. The 80 chosen stories as written went to two sets of checkers (`check-1a`, `check-1b`).

| | clashes | stories with one |
|---|---|---|
| first checkers | 43 | 36 |
| second checkers | 41 | 32 |
| both found one in | | 27 |
| one did | | 14 |
| neither | | 39 |

- **About half of the chosen stories disagree with themselves somewhere**, and in a third two checkers who saw nothing of each other both said so, most often about the same lines (seven rescued and then "all six are well"; phones that ring for fifty minutes from 1:50 and a knock at 2:30; four thousand minutes given as two days and twenty-two hours).
- **Checkers and readers find different things.** Of the stories where a reader had stopped at a figure, the checkers found a clash in about two in three, sometimes a different one. They found others no reader had stopped at (a census that leaves too few of one kind, a boy of nineteen who has finished a training that runs to twenty), and they passed places readers stopped at that turn out not to be clashes at all (thirteen and forty-one do make fifty-four; the reader stopped to add them). Both lists are wanted.

**The repair with both lists.** `versus.py repair` now takes checkers' runs as well as readers' (`--notes notes-5 notes-6 notes-7a notes-7b check-1a check-1b`) and gives the editor two lists; `repair-lost.md` tells it to make the two places of a clash agree by the smaller change, and to check the note against the story first. 55 of the 80 stories had a note. One came back unchanged; the rest were changed in two places and eight words at the median (22 places and 94 words at most). The 80 as repaired (`best-5s-fixed2`, `p2-best5s-fixed2`) then went to fresh checkers (`check-2`).

| the 80 chosen stories | clashes | stories with one |
|---|---|---|
| as written (two sets of checkers) | 43, 41 | 36, 32 |
| repaired (fresh checkers) | 6 | 6 |

Of the 41 stories a checker had flagged, 5 still have a clash, most of them a different one from before; of the 39 that had been clean, one has a clash now. Fresh checkers reported about six fewer clashes in seven. The newly flagged story needs passage-level review to establish whether the edit introduced the inconsistency.

**The follow step of the writer is therefore: two counting readers and two checkers read the chosen story, one editor mends what they listed.** What it has been shown to do: places where a fresh reader loses the thread, 0.61 a reading to 0.33 (readers' notes only); places where the story disagrees with itself, 42 to 6 (both lists); laughs, cares and the mark unchanged. What has not been measured yet is the counting readers on the stories repaired from both lists, and the whole of it on prompts none of it has seen; both are in the run on the third set (`p3-*`).

## 27 November 2026: a reader from another family (Codex), and the repair read twice

He signed the Codex CLI in at 13:17 UTC. `judge/codex.py` gave it the plain reader's instructions (`judge-0.md`) and the same dealt pairs, each hand-off as one message, in an empty folder.

**On the people's contests (`tune-1`, 152).**

| reader | right | said `sure` | chose the story it read first |
|---|---|---|---|
| opus | 123 (81%) | 32 of 34 | 93 |
| the writer model | 126 (83%) | 47 of 47 | 88 |
| Codex | 119 (78%) | 64 of 69 | 81 |

- It is no better, and it mostly misses the same contests: of the 16 that all five Claude readings get wrong it gets 12 wrong, and of the 102 they all get right it gets 98. So the ceiling near four in five is not one family's blind spot; those 16 are contests where the votes went against any careful reader.
- It agrees with opus on 128 of 152, less often than opus agrees with itself (140) or with the writer model (137). Where the two agree they are right 85 times in a hundred, the same as any two readers who agree; where they differ opus is right 14 times and Codex 10. A majority of opus, the writer model and Codex is right 124 times, no better than the best of them alone. **Adding it to a panel does not improve the judge.**
- It says `sure` twice as often as opus and is right as often when it does (64 of 69), and it leans less to the story it read first.

**On ours against the people's (`base-3`, the 24 top stories).** Codex chose ours 23 times in 24 retold and 22 in 24 as written; opus 24 and 22. A model from another maker also puts a model's stories above the people's best, so that is not our own model flattering itself. It is still two models; only a person reading settles it.

**On two of ours, both orders, set beside opus's readings of the same pairs.**

| | opus | Codex |
|---|---|---|
| told single story against plain (`want-4p`) | 19 to 12, split 9 | **8 to 17**, split 15 |
| told and chosen against plain (`p2x-base-0`) | 26 to 5, split 9 | 21 to 13, split 6 |
| the best of four against a fifth (`c4-0`) | 22 to 6, split 12 | 28 to 5, split 7 |
| the same on the second set (`p2c4-0`) | 22 to 5, split 13 | 19 to 10, split 11 |

Where both readers settled on a story they settled on the same one 81 times and on different ones 17.

- **The choosing is confirmed from outside.** The story opus's readings picked beat a fresh one 47 to 15 by Codex (44 to 11 by opus). The picking is not opus agreeing with itself.
- **The brief is not.** By Codex the plain writer beat the told one 17 to 8 on the first set, where opus had the told one ahead 19 to 12 (and 44 to 22 over two comparisons). Told and chosen together still beat plain by Codex, 21 to 13, but by less than opus's 26 to 5. So what an outside reader credits is mostly the choosing. Whether telling the writer his seven wants makes a better story, or only one this family of reader likes better, is now an open question, and it is his reading that answers it.

**The repair, read twice.** The 55 stories repaired from both lists and the same 55 as written went to two more sets of counting readers (`notes-8`, `notes-9`), never both versions to one reader.

| 55 stories, two readings each | places lost | readings with a place lost, of 110 | laughs | cares | the mark |
|---|---|---|---|---|---|
| as written | 0.41 | 44 | 6.73 | 6.39 | 8.55 |
| repaired from both lists | 0.25 | 28 | 6.62 | 6.16 | 8.46 |

Story by story the repaired version loses the reader less (0.15 fewer places, standard error 0.06; fewer in 20 stories, more in 8). Laughs, cares and the mark do not move beyond chance (cares down 0.23 with a standard error of 0.17, and level in the second reading; the mark down 0.08, standard error 0.07). All of the gain is in the 35 stories a reader had noted (0.51 to 0.31 in the first reading); in the 20 with only a checker's note readers lose the thread as often after as before (0.20), because those clashes are ones readers do not stop at.

**The third set** (`p082` to `p121`) is written: `p3-a`, `p3-b`, `p3-c` (told) and `p3-base` (plain), 40 stories each. `sel3-ab` is read (14 to 13, split 13). Nothing further was run on it: he asked for a commit and a summary at 13:27 UTC with the week's allowance nearly used.

## Earlier Opus follow-up

The third Opus set reached its first selection reading. The current Writer uses the Sol and Astra recipe. Its benchmarks are recorded below.

## 27 November 2026 — scoring repairs, full-thread retrieval and a blind personal ballot

Fixed reversed choices and trait answers, the solo count tie-break and small solo deals. Windows hand-offs now resolve native paths and validate filled-in ballots. Writer comparisons join on the source prompt ID. Both orders must agree and meet the confidence and comparative-follow checks to settle a choice. A challenge retains incumbent stories on skipped and unread prompts. The round-robin picker records provisional leaders and verifies opponent coverage.

On a protocol fixed before reading the new shard, the seven-question Judge and plain reader each retrieved the true first-place story on 26 of 80 complete threads. Both were correct on 21, each alone on five, and both missed on 49. The full record includes all 2,524 ballots with their order, exact instructions, request hashes and source keys. The repaired rule confirmed 6 correct and 11 wrong picks for the Judge and 13 correct and 20 wrong picks for the plain reader. [Report and replay commands](evaluations/top1-2026-11-27/REPORT.md)

Jamie liked both fresh drafts of the machine-language prompt and preferred A. Both readers chose B first and A in reverse order. Neither settled the pair. The exact rejected version of *A New Body* and the evidence about the evolving ending of *The Weight of Falling Up* are now recorded. On a new reading of *What the Town Owed Her*, both readers chose the rejected final twice. The Judge called it harder to follow both times, which prevented promotion. [Human ballot](evaluations/top1-2026-11-27/personal/human-ballot.json) · [Historical record](evaluations/top1-2026-11-27/personal/feedback.json)

## 27 November 2026 — a trained field Judge and independent Writer validation

Trained lexical and neural preference models on 88,075 stories and 156,957 within-prompt comparisons. Fit the full-field combination on 384 separate study prompts and selected it on 192 tuning prompts. It retrieved 72 tuning winners against 64 for the plain reader. On 240 previously unused Reddit threads with 1,967 stories, the trained model and plain reader each retrieved 82 winners. The seven-question reader retrieved 85. Timing was available during fitting of the exposure-adjusted alternatives. New drafts are judged from their text and blind readings. [Protocol and findings](evaluations/ranker-2026-11-27/REPORT.md)

For two-draft comparisons, development selected the seven-question reader's primary choice, with agreement from a separately learned model required for a recommendation. On 157 decisive human votes on model-written fiction, the frozen policy matched 99 and the plain reader matched 101. The policy got 34 of its 49 recommendations right and missed the registered threshold for automatic Writer replacement. The current Writer entry therefore provides an advisory ranking and preserves the incumbent draft. [Human test and replication](evaluations/ranker-2026-11-27/arena-pooled/metrics.json) · [Writer entry point](writer_judge.py)

Jamie preferred B on both new blind pairs. The Judge predicted B on both and qualified only the briefcase. On the previous machine-language pair it forced B, while Jamie preferred A and liked both. The historical check also preserves the exact rejection of *All My Hands* and the version-specific feedback on *The Weight of Falling Up*. [Personal ballots and prediction digests](evaluations/ranker-2026-11-27/personal/ballot-evidence.json)

## 27 November 2026 — independent confirmation of the whole-field selector

An equal blend of the trained field ranks and the two brackets picked 75 of 192 tuning winners, up from 72 for the trained model. In the second independent 240-thread test it picked 85. The seven-question reader picked 86, the trained model 81, and the plain reader 76. The seven-question bracket led on both holdouts, with 171 of 480 winners versus the plain reader's 158. The active release uses that bracket for first place in fields of at least three and the trained order for the remaining drafts. [Protocol](evaluations/ranker-2026-11-27/FIELD-CONFIRMATION.md) · [Audit and paired results](evaluations/ranker-2026-11-27/field-fusion/incumbent-evidence.json)

The Writer run report replays the saved ballots for both draft orders, groups each comparison by prompt, and reports exact uncertainty intervals and literary trait differences. [Writer report command](writer_tuning.py)

## 27 November 2026 — additional challengers for comparing two Writer drafts

On the development cohort of 79 decisive human votes, the higher-effort requester reader got 49 right, the higher-effort plain reader 46, and the deployed two-draft policy 48. The Stanford Creative Writing Verifier got 45, the Skywork model 43, and the best mixture 47. The register required three added correct choices or enough qualifying recommendations to meet the precision bound. The current two-draft Judge stays advisory for Writer changes. [Trials, ballots and model scores](evaluations/ranker-2026-11-27/REPORT.md#testing-alternatives-for-two-draft-writer-decisions)

## 27 November 2026 — paired Writer tuning

Reconstructed the `wants-1` Writer with the same three-draft plain selection, up to two additional drafts, two cold readers, two consistency checkers and the documented minimal repair. Opus returned its weekly limit, so every writing arm used GPT-6.2 Sol at high effort. The frozen Astra Judge and plain reader read each final pair in both orders. The same chosen draft supplied the inputs to both revision changes.

| Sample and change | Plain wins–losses–unresolved | Judge wins–losses–unresolved |
|---|---:|---:|
| Development, causal repair | 20–8–52 | 23–7–50 |
| Development, the payoff pass | 6–1–73 | 6–1–73 |
| Confirmation, causal repair | 21–10–49 | 26–8–46 |

The tested Writer uses causal repair. Saved the precise final prose, generation and revision responses, draft assignments and raw reader ballots. The replay regenerates the choices without new inference. [Trial report](../writer/evaluations/writer-2026-11-27/REPORT.md) · [Writer command](../writer/README.md)

The baseline drafting pass repeated flood-related material across many unrelated prompts. Tested a one-sentence change that ties the stakes to the given premise and the characters’ choices. On two samples of 40 matched first drafts, the change won 43–21 with the plain reader and 34–26 with the Judge overall. Drafts with flood terms fell from 31 to 15. This comparison tested the first-draft stage. [Drafting results and ballots](../writer/evaluations/writer-2026-11-27/REPORT.md#grounding-stakes-in-the-premise)

## 27 November 2026 — full Writer test of premise-specific stakes

Adopted the premise-specific brief for all initial and challenger drafts in the causal-repair Writer. On 160 fresh prompts the plain reader preferred it 101–23 with 36 unresolved. The Judge preferred it 84–42 with 34 unresolved. The predeclared adoption rule required a positive plain-reader sign test below 0.05 and a positive Judge result. The plain-reader one-sided p was 3.74 × 10⁻¹³. [Release evidence](../writer/evaluations/premise-stakes-full-2026-11-27/REPORT.md)

The new brief won on dialogue 114–20, followability 106–24 and prompt fulfillment 96–28. The previous brief won on bigger stakes 151–4. Flood-related terms occurred in 25 new-brief finals and 58 previous-brief finals. Replayed all 320 finished stories and independently counted 640 blind pair ballots in both presentation orders. [Ballot table](../writer/evaluations/premise-stakes-full-2026-11-27/comparison/ballots.tsv) · [Paired reading examples](../writer/evaluations/premise-stakes-full-2026-11-27/examples.md)

## 28 November 2026 — audit follow-up and human-vote confirmation

The plain reader is the Writer’s selection instrument. Use the seven-question reader to learn what changed between drafts. The Reddit-trained model is a research comparison. The current Writer and the new paired command use the plain reader without loading the ranker.

Froze the readers and their roles before fetching Arena shards 4 and 5. The two shards supplied 91 distinct fiction pairs and 74 decisive human votes. The seven-question reader matched 48, the plain reader 45, and the Reddit lexical model 37. The difference between the readers had exact McNemar p = 0.508. Shard 6 stays sealed for a future fixed test. The earlier 171 of 480 Reddit retrieval count is descriptive because both batches informed the release choice. [Arena results and ballots](evaluations/generated-fiction-2026-11-28/REPORT.md)

Restored the dataset table and rebuilt it with cleaned body instructions on 401 of 5,122 prompts. The split, index, votes, and rankings match the previous table. The builder now uses a stable sum for VADER’s compound scores and exact arithmetic for sentiment thresholds. Windows and Linux produced the same table and index byte for byte. Archive verification checks paths and digests independently of directory sort order. All 26 tests passed under Windows and Linux. [Dataset build](../dataset/README.md)

## 28 November 2026 — the full Writer against one draft

On 96 previously unused WritingPrompts IDs, the released Writer won 72–8 against a single plain draft by the plain reader and 81–6 by the seven questions. Against one draft with the current brief, it won 58–15 and 62–18. On the same selected draft and observations, causal repair won 26–4 and 27–6 against minimal repair, with 57 identical pairs. Replayed all four story versions and verified 924 final ballots independently. [Writer benchmark](../writer/evaluations/baseline-2026-11-28/REPORT.md)

## 28 November 2026 — three blind personal ballots

Jamie chose A, A and B and liked both drafts in Pair 3. He preferred the single plain draft in Pair 1 and the full Writer in Pairs 2 and 3. Both readers picked B in both orders on Pair 3 and split on the first two pairs. Only the plain reader’s Pair 3 choice met its qualification rule. [Personal ballots and prereading predictions](../writer/evaluations/personal-2026-11-28/results.json)

## 29 November 2026 — 662 prompts suggested for the library

Ranked the 5,122 dataset prompts by resemblance to the 340 in `stories/` and listed the best 662, with 60 reserves. The score averages three prompt readers, each cross-fitted so no prompt is scored by a model that saw it. Held-out library prompts land above the 662 cut 76% of the time, against 13% by chance. Decided: no votes, prompt scores or story text were used; the list follows the library’s subject mix; 32 prompts that depend on a franchise, brand, real person or meme were left out because the library has none. 111 of the 662 are in the sealed historical split and are marked. Nothing was added to `stories/` folders. [The list](../stories/SUGGESTIONS.md)

## 29 November 2026 — writing and editing the archive

The archive held 340 distinct prompts. The released Writer produced a story for each, and the plain reader cast 2,464 blind pair ballots across the production runs. Each manuscript received an editorial reading against its prompt and an independent proof. The edits changed 337 stories. Read the seven groups of linked stories together to check details a single manuscript could leave plausible, including the invasion count at the Bay and what the first vampire stole from the sun. [Reading index](../stories/INDEX.md)

Three alternate revisions went back to both paired readers. In *A Single Grain*, the new climax gives Kit a choice about copying his mind and removes a floodgate sacrifice already used in *All Accounts Due*. The plain reader chose the revision in both orders. The seven-question reader preferred the original, so the established selection rule decided the edition. Replayed the saved drafting, judging and editorial decisions and verified each finished file against its original prompt. [A Single Grain](../stories/a-single-grain/story.md)

## 29 November 2026 — importing the ranked prompts

Imported the 662 ranked prompts as `stories/<dataset-id>/prompt.md`. Each prompt matches its dataset source byte for byte. The ranked list links to each imported file. [Imported prompts](../stories/SUGGESTIONS.md#the-662)

Jamie requested a prompt-only import. The Writer and Judge run was paused, and the 162 stories it had already added to the library were saved in its local run archive. At that point each of the 662 imported folders held only its original prompt.

Jamie clarified that the prompt-only instruction applied to the dataset. Restored all 162 original manuscripts, verified each against its saved editorial version, and resumed the Writer and Judge for the rest of the ranked prompts.

One background worker continued during the pause. It saved 49 drafts and 20 ballot requests in the local run archive. The publication records show zero library additions during that interval. The resumed run used those saved requests.

## 29 November 2026 — original stories for the 662 imported prompts

The Writer produced 2,323 drafts for the 662 ranked prompts. The Judge’s plain reader cast 4,646 blind pair ballots to choose among them. Each selected manuscript received an editorial reading against its prompt and an independent proofread. That pass made 2,726 direct edits across 658 stories. The ranked list links each finished story to the prompt that inspired it. [Read the 662 stories in prompt order](../stories/SUGGESTIONS.md#the-662)

Collection editors also read stories together. Two had the title *The Good Scissors*, and both brought back the family scissors near the ending after an early joke about who would keep them. Both readers preferred the existing cryonics manuscript to a full rewrite in both presentation orders. A direct edit kept the photograph of the sisters and changed what Rita does with it. The story took its title from the immigration officer’s opening question. [Do You Have a Return Date?](../stories/do-you-have-a-return-date/story.md) · [The Good Scissors](../stories/the-good-scissors/story.md)

The prompts were the only dataset text used in drafting or judging. A separate check compared the finished manuscripts with all 43,897 archived responses. It found 48 passages sharing at least 19 consecutive words after normalization. All traced to wording supplied in the prompt, including six cases with a corrected typo or a neighboring article or pronoun.

## 29 November 2026 — checking Claude’s editorial pass

Claude’s editing session produced two pilot reports. Each pilot covered 16 stories. The first recorded edits to 14 manuscripts and the second to 13. Twenty later batch jobs show a failed status, some after editing working copies. The final transfer to the library never ran. I compared all 1,002 manuscripts and 1,002 prompts with Claude’s pre-review backup. Every file matched byte for byte.

Exactly 238 manuscripts begin with *The first*. That includes 75 from the original archive and 163 from the ranked prompts. Counting distinct manuscripts containing each whole word gives 124 for “Ruth” and 94 for “Vale.” Claude reported 61 for “Vale.” Its summary also mentioned two possible title mismatches. Their identities remain unverified.

Two pilot findings hold up on the page. In *A Pet Human*, Ada has one of her father’s boots on, and his next sentence leaves it unclear which boot he lost in the well. In *The Good Tape Measure*, Ruby’s text calls the photograph “Dad’s,” although she calls the man in it Grandpa when she explains how she sent the messages. The proposed change to *A New Body* is a matter of emphasis. Fara already turns her shuttle upright between the sill and the descending gate. [A Pet Human](../stories/a-pet-human/story.md) · [The Good Tape Measure](../stories/the-good-tape-measure/story.md) · [A New Body](../stories/a-new-body/story.md)

## 29 November 2026 — editing all 1,002 library stories

Read and independently proofread the 340 archive manuscripts and the 662 original stories written from ranked prompts. The pass changed the prose in 776 stories and corrected six titles. Four of the retitled stories also received prose edits, bringing the total to 778 stories changed. All 1,002 original prompt files matched the pre-review copies byte for byte. The reading index now shows the revised openings. [Reading index](../stories/INDEX.md)

Claude’s full pilot working copies were unavailable. The recorded findings were checked against the 32 local manuscripts, and the repository’s readers reviewed the other 970. Twenty-seven pilot manuscripts received edits. In *The Good Tape Measure*, Ruby now identifies the photograph by the pear her grandfather is eating. The clue gives her mother the right photograph while preserving the later revelation of who sent the messages. In *A Pet Human*, Ada still wears one of her father’s boots. Cutting the sentence about losing a boot in the well lets that image stand. [The Good Tape Measure](../stories/the-good-tape-measure/story.md) · [A Pet Human](../stories/a-pet-human/story.md)

Of the 238 stories that opened with *The first*, 110 now open differently. *Before She Paints the Ending* begins, “A pirate came through the returns slot.” In *Apes in Orbit*, the first rock lands in the humans’ empty chair, the second knocks down the bell, and Mara tells her crew to hold the next shot. Readers also checked the 19 manuscripts in the seven linked groups against their shared timelines. [Before She Paints the Ending](../stories/before-she-paints-the-ending/story.md) · [Apes in Orbit](../stories/apes-in-orbit/story.md) · [Linked stories](../stories/INDEX.md#linked-stories)

The six corrected titles were listed under their new names in the alphabetical index. The folder names stayed in place until the title-based rename below.

| Previous title | Edited title |
| --- | --- |
| The Blue Fires of Bittermouth | [A Knock at Six](../stories/a-knock-at-six/story.md) |
| The Closed Day | [The Second Rule](../stories/the-second-rule/story.md) |
| The Hollow Cask | [An R with Four Legs](../stories/an-r-with-four-legs/story.md) |
| The Last Bus to Briar Hill | [There’s a Goose](../stories/theres-a-goose/story.md) |
| The Noon Hare | [Within Sandwich Distance](../stories/within-sandwich-distance/story.md) |
| The Seventh Night | [The Paladin’s Trousers](../stories/the-paladins-trousers/story.md) |

## 29 November 2026 — story folders named by title

Named all 1,002 story directories after their published titles. Renamed the 662 ranked folders and 11 archive folders. The ranked list retains the dataset IDs, and `suggestions.tsv` maps each selected ID to its story directory. Updated links in the reading index, ranked list and editorial log. The story, prompt and reference art files match their previous versions byte for byte. [Reading index](../stories/INDEX.md) · [Ranked prompts](../stories/SUGGESTIONS.md#the-662)

## 30 November 2026 — starting a story from chat

Chose a leading `[WP]` for a direct story request. Jamie can use the same tag he sees on the prompts in his collection. This project's chat passes the premise to the released Writer and links to its finished manuscript. A hash of the premise identifies the run so a repeat submission can reuse the saved drafts and ballots. A second submission while the Writer is busy reports the active run.

Tested a multiline prompt from chat text, standard input, and a prompt file. All three reached the same run. A different premise got its own directory. The tests also covered a quoted tag, an empty submission, retry after an interruption, and the existing file command with an explicit output path. All eight Writer tests passed on Windows and Linux.

A live tagged submission produced three drafts. The plain reader cast six ballots, and the Writer finished the selected story after two cold readings and two consistency checks. Submitting it again replayed the saved decisions offline. All 20 run files matched the first run byte for byte. [Start a story](../writer/README.md#start-a-story)

Jamie asked to keep attached images as reference art. The chat instructions now direct both prompt attachments and later images for the same story to its library folder, so the originals stay together across Writer runs. [Story folder layout](../stories/README.md)

## 2 December 2026 — editorial audit of the nine open story PRs

Read all nine submitted manuscripts against their own prompts. Each story delivers its premise. Three passages need a small edit so the reader can follow the action.

| PR | Editorial reading |
| --- | --- |
| [549 · Six Feathers for Ada](https://github.com/BoundlessStudio/story-computing-machine/pull/549) | Clarify what Pike's ledger records. Ada says Nell is the only visitor written down, the mourner says the book will show two, and the escape depends on Pike letting three out. The chipped bowl at the end shows what survives Nell's lost memories. |
| [550 · Living Ink](https://github.com/BoundlessStudio/story-computing-machine/pull/550) | Ready. The angel can replay Ruth's voice, but Sal still has to tell Nell why she pulled the lever. Letting Sal help carry the lamp gives Nell a credible first step toward her. |
| [551 · Two Bells](https://github.com/BoundlessStudio/story-computing-machine/pull/551) | Ready. Iona feels the moon's pulse falter while she is still waiting for Nell's signal. Nell asking whether she ate brings the story back to the two people who had to make the landing work. |
| [552 · Make a Little Room](https://github.com/BoundlessStudio/story-computing-machine/pull/552) | Show how Iona gets beyond the wall. The escape route is a low canal arch and the gap above the hatch barely accommodates her arm before her last growth. Lifting the grille clears the barge's way. The reader still needs to see which way Iona takes. Keep the angel's request for sanctuary. |
| [553 · The Third Ambassador](https://github.com/BoundlessStudio/story-computing-machine/pull/553) | Place Alder within reach of the trapped foot. The root is across the pool and the last stepping stone disappears. Alder next levers the branch while his heels slide on gravel. The difference between Tansy's counts of eighty-six and eighty-four is deliberate and earns the two leaves from the crown. |
| [554 · Orange Socks](https://github.com/BoundlessStudio/story-computing-machine/pull/554) | Ready. The father oils the gate that will destroy his orchard. His choice lands before he explains why he sold the orange, and peeling the last fruit together pays off the opening. |
| [555 · Knock It Home](https://github.com/BoundlessStudio/story-computing-machine/pull/555) | Ready. The neighbors put the broadcast catchphrases to work during the rescue. The boy breaking off to call for his gran earns the last drawing. |
| [556 · One Purple Shoe](https://github.com/BoundlessStudio/story-computing-machine/pull/556) | Prose ready. Tess knows how to turn the cuff from watching her mother at bedtime. That ordinary knowledge earns the rescue and gives the voluntary smile at the end its meaning. Add the missing index row. |
| [557 · Three Pennies and a Button](https://github.com/BoundlessStudio/story-computing-machine/pull/557) | Prose ready. The egg's marginal corrections turn from funny to painful when Nessa reaches for the manual after her child says it hurts. The last request to hear the compliment again brings back the opening joke. Add the missing index row. |

Read together, the first three stories all give a daughter or niece the name Nell. PRs 551 and 552 also feature unrelated protagonists named Iona. PRs 555 and 556 both put a woman named Mara in a flood on public transit and make her injured or trapped hand central to the rescue. Changing one name would make the two rescues easier to distinguish in the collection.

Tested the combined effect of all nine PRs on the reading index against main at `5e2e7694`. The combined index still claims 1,003 stories and has 1,009 distinct rows. The combined tree holds 1,013 manuscripts. Two omissions predate the PRs, *For the Other Thing* and *Party of Four Hundred*. Adding the two missing PR rows brings the existing index to 1,011. Including the two older stories as well brings it to 1,013. Every existing row links to its manuscript and prompt.

All nine saved Writer runs replayed offline. Eight archived manuscripts match the output byte for byte. PR 552 adds a Markdown title above identical prose. All nine premise texts match the run inputs after accounting for Markdown headings and the chat tag. All 12 reference PNGs match their original attachments byte for byte. A case-insensitive check of consecutive word sequences found no shared twelve-word passage between any submitted manuscript and another submission or any of the 1,004 manuscripts on main.

Jamie asked to fix the stories and merge the PRs. Pike now reads the same group entry Nell describes before the escape. Iona climbs over the wall above the arch where the barge passes. The birch root reaches Alder's gravel shelf, placing the trapped frog within reach of his sword. Compared each complete revision with its submitted manuscript on the original prompt. The plain reader and the seven-question reader chose each revision in both presentation orders, for twelve revision choices across three stories. Renamed the bus driver Rosa in *Knock It Home* to distinguish her from Mara in *One Purple Shoe*.

Added the four missing index entries and reconciled the headline with all 1,013 manuscript folders. The original 340 archive prompts and 662 selected dataset prompts remain identifiable as the collection the Writer first completed. [Reading index](../stories/INDEX.md)

## 2 December 2026 — 1,000 more prompts for the library

Imported the 60 November reserves and selected another 940 from the 5,122 dataset prompts. Used the 340 original picks as the taste reference so the earlier imports would not redefine what counts as a match. Ranked candidates by averaging three standardized scores from MiniLM-L6-v2 and BGE-small-en-v1.5 sentence embeddings and a word-and-phrase TF-IDF model. The classifiers used five folds of original picks and study prompts. Tuning and sealed prompts were scored outside training. Selection used prompt text alone.

Grouped the original picks into 14 subjects to keep less common subjects represented. Screened candidates for existing wording, close retellings and premises that rely on outside references. Verified all 1,000 new files byte for byte against their source prompts and checked both prompt links in every list entry. The library now holds 2,013 prompts. The new batch includes 703 study, 134 tuning and 163 sealed prompts. [Browse the 1,000 imported prompts](../stories/PROMPTS-2026-12-02.md)

## 2 December 2026 — stories for the 1,000 imported prompts

Started the released premise-stakes Writer on the December import list, in its recorded order. The first prompt uses the single-file command. The others use the same released Writer in groups of eight so that readers can evaluate independent pairs together. The plain reader sees both presentation orders, and the chosen draft goes through the normal continuity checks and causal repair. Prompts involving real-world dangers receive a direction to keep the mechanics offstage.

Each completed group is replayed from its saved drafts, ballots and observations. A final reader checks each manuscript against its source prompt and suggests a title from the finished story. The filing step adds the story beside its prompt and links it in both indexes. [December collection](../stories/PROMPTS-2026-12-02.md)

## 3 December 2026 — December stories complete

Completed all 1,000 stories from the December import. The released Writer generated 3,597 drafts. The plain reader recorded 7,194 blind comparisons, including both presentation orders. The final editorial checks led to additional scene edits in 3 manuscripts, each of which passed a new independent reading. Verified the source prompt bytes, the replayed Writer outputs, the filed manuscripts and all 1,000 pairs of story and prompt links. The reading index now contains 2,013 manuscripts. [Read the December collection](../stories/PROMPTS-2026-12-02.md)

## 3 December 2026 — editing the 1,000 December stories

Read each complete manuscript against its original prompt and edited it in place. Every version went to a separate reader who checked the premise, character choices and continuity from beginning to end. When that reader changed a passage, another reader received the revised story and prompt for a fresh read. All 1,000 finished with a clean independent reading. Across 1,463 proofreading reads, the proofreaders made 537 of the 5,931 paragraph edits. The prose changed in 984 manuscripts. The editor and proofreader accepted the other 16 as written. [December collection](../stories/PROMPTS-2026-12-02.md)

In *A Hand on a Dragon’s Tooth*, Elsie distinguishes the eleven people she sees escape from the twelve the dragon carried. Harl has a reason to keep searching, and Len helps haul him and the missing girl back to the steps before he returns to the winch. In *Don’t Let Cal Steer*, the story establishes before Cal dives that dying takes him back to his memories at seventeen. His choice gives the wedding photograph at the end its weight. [A Hand on a Dragon’s Tooth](../stories/a-hand-on-a-dragons-tooth/story.md) · [Don’t Let Cal Steer](../stories/dont-let-cal-steer/story.md)

Updated the reading index for the 155 revised openings. Of the 239 stories that began with *The first*, 134 still do. Replayed the recorded edits from the original manuscripts to the filed versions, checked all 1,000 source prompts against the dataset, and verified the links for all 2,013 manuscripts. The 1,013 earlier manuscripts matched their pre-edit copies byte for byte. [Reading index](../stories/INDEX.md)

## 3 December 2026 — December story folders named by title

Named the 1,000 December story folders after their published titles. The December list keeps the original dataset IDs as prompt labels. [Reading index](../stories/INDEX.md) · [December collection](../stories/PROMPTS-2026-12-02.md)

## 5 December 2026 — recurring plots in Jamie’s stories

Read the nine recent direct submissions with their prompts and twelve reference images. Water determines the outcome in five stories. The moth witch also escapes along a canal. The frog’s crossing follows from Jamie’s waterfall setting, while all three drafts of the talking tattoo independently invented a flood controlled by a gate or spillway. The review also traces repeated public-transit rescues, sacrifices of a family livelihood, family farewells in comic premises, names and stock reactions.

In a deterministic sample of 48 December imports, water was major in 22, supporting in nine and incidental or absent in 17. Six of twelve sampled earlier original-archive manuscripts also had major water plots. Compared the initial drafts, selected draft and filed versions across all 1,000 December prompts. Flood-word counts in the three initial columns were 211, 176 and 211. They fell to 159 at selection and ended at 160 in print. The proposed Writer trial targets variety among the candidates and compares the winners across unrelated prompts. This preserves a place for water where the premise earns it. [Detailed review](../writer/evaluations/prompt-fidelity-2026-12-05/REPORT.md) · [Paired readings](../writer/evaluations/prompt-fidelity-2026-12-05/READINGS.md) · [Draft evidence](../writer/evaluations/prompt-fidelity-2026-12-05/stage-markers.tsv)

## 6 December 2026 — independent story alternatives

Released a Writer that keeps one fully developed incumbent and gives each subsequent writer the original prompt and a short account of what earlier finalists invented. The new writers discover their own conflicts and endings. A separate reader checks the complete prose against the prompt before selection. Earlier experiments with supplied endings reduced repetition but lost the matched comparisons, including a 3–12 result after checking prompt fidelity.

On fourteen public study prompts and six of Jamie’s direct prompts, repeated plot pairs among three initial finalists fell from 16/60 to 0/60. Shared substantial invented setups fell from 52/60 to 26/60, and drafts missing a prompt requirement from seven to one. Twelve winners were textually identical. Of the eight changed manuscripts, the independent plain reader preferred five new and one previous story, splitting on two. It favored the new Writer over a single draft 13–3 with four unresolved. Both full-book readings found fewer repeated pairs, but eight pairs still registered in both orders for each collection. The tattoo’s floodgate still wins, while the guardians now hold their broadcast open until every room in the threatened hotel answers. [Release report](../writer/evaluations/independent-stories-2026-12-05/REPORT.md) · [Group reading](../writer/evaluations/independent-stories-2026-12-05/READINGS.md)

## 6 December 2026 — selecting winners across prompts

Released the selector that compares each finished finalist with the last twenty winners for other prompts. A fresh history starts empty. Tested four variants on the previous Writer’s exact 66 finalists across fourteen public prompts and six direct submissions. Both orders of the full-book audit found two of the same specific repeated plot pairs in the released collection and seven in a fresh reading of the previous collection. The confirmed broader setups fell from eighteen to six. Both anonymous book preferences favored the new collection. The narrower interventions won their direct book comparisons but left five or six confirmed repeats, above the threshold set for them.

Ten winners stayed identical. On the ten substitutions the plain reader preferred six earlier manuscripts and split on four. The changed fisherman story breaks the parent-guided rescue shared with the Mars landing. The blackout and guardian stories still hinge on a worker who knows how to get old machinery moving. Neither whole-book audit found a material prompt departure. Replayed the archived ballots and exercised shared history across a tagged submission and a batch, including offline replay. [Matched results](../writer/evaluations/collection-selection-2026-12-06/REPORT.md) · [Read the twenty pairs](../writer/evaluations/collection-selection-2026-12-06/published/WINNERS.md)

## 10 December 2026 — Please Bring to the Gate

Filed the released Writer’s manuscript under the title *Please Bring to the Gate*, taken from Dennis’s delivery instructions. The [story](../stories/please-bring-to-the-gate/story.md) sits beside Jamie’s prompt and original reference image.

## 10 December 2026 — A Crown Worth Abandoning

Jamie found that the first manuscript told the king’s story. The revision gives Edda a personal stake in the flooding at Bellwater. She discovers what her own dedication ceremony cost the town and gives up the house she designed to let the river through. Filed the revision with Jamie’s original premise and illustration. [Read the story](../stories/a-crown-worth-abandoning/story.md)

## 11 December 2026 — Which Thursday Len?

Filed the manuscript as *Which Thursday Len?* because several versions of Len come to proofread the same Thursday edition of the newspaper. [Read the story](../stories/which-thursday-len/story.md)

## 11 December 2026 — The House on Thistle Street

Filed the version in which the angel and demon have known Martin since birth and disagree about what his lifelong habit of helping other people cost his daughter. The judgment draws on the same memories for both sides, following Jamie’s request to make both judges believable before they decide where his soul goes. [Read the story](../stories/the-house-on-thistle-street/story.md)

## Next

1. When testing another stakes brief, measure whether restoring the household-errand clause adds scale and preserves reader preference. Use the same prompts and the same selection and repair procedures in each arm.
2. Develop further Judge changes on opened human-fiction cohorts. Freeze one candidate before using Arena shard 6 and preserve the source manifest and original ballots.
