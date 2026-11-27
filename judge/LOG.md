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

## Next

1. **A judge that cannot follow polish.** (Dealt, not run: `judge/retell.md`, `tmp/judge/tune-1/handoffs/retell-NN.txt` for retellers on opus; then `variant tune-1-tb tune-1 --kind retell --who both`, `batch tune-1-tb --judge judge/judge-6.md --per 10`, score. For the polish check the rewritten losers need retelling too.) A reader retells each story plainly (what happens, in order, the turn, the last beat, each joke's idea), and the pair judge chooses between the two retellings. Try it on `tune-1` untouched and on the rewritten sets (`tune-1-rl`): it is wanted if it stays near 75% and does not move when the loser is rewritten.
2. **A steadier mark.** Give the solo reader three fixed reference stories from the study split with their marks (a 2, a 5, an 8) before it marks, and see whether marks rank `tune-1` contests better than 76%.
3. If either wins, test it on prompts from an unopened shard (`/home/claude/lab/wp/raw/`), pass mark set first, run once.
4. The writer baseline (`judge/versus.py`, `tmp/writer/base-1/`): the writer model is out of quota until 2 December; run it on opus if that is still so.
