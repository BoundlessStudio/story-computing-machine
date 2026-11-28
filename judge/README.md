# The judge

Jamie, 26 November 2026: "you need to build the best story judge ever based on the dataset if it correctly judge the dataset then we can use it judge our work."

The judge is built from the dataset and was tested against the readers' votes in it. `judge/LOG.md` has the whole trail. This page says what the judge is, how far it can be trusted, and how to use it.

## Rank drafts for the Writer

Give the trained Judge the prompt and complete drafts. It returns a ranking, the two readings behind its literary marks, and whether the evidence supports a recommendation. The active release and its independent accuracy are recorded in the [Writer Judge evaluation](evaluations/ranker-2026-11-27/REPORT.md).

```powershell
py -3.13 judge/writer_judge.py rank --prompt prompt.md --draft first.md --draft second.md --out tmp/draft-reading
py -3.13 judge/writer_judge.py rank --prompt prompt.md --draft first.md --draft second.md --out tmp/draft-reading --replay
py -3.13 judge/versus.py judge-runs run-a run-b --out tmp/run-comparison --select selected-run
py -3.13 judge/writer_tuning.py run-a run-b --out tmp/run-comparison
```

For three or more drafts, the active release puts the seven-question bracket winner first and uses the trained scores to rank the remaining drafts. The bracket chose 171 of 480 Reddit winners on two untouched samples. The plain reader chose 158. On a previous release, replay with the matching `--release` file. The original trained comparison used `judge/evaluations/ranker-2026-11-27/frozen.json`.

Use a fresh output directory for each comparison. The Judge saves the anonymous draft key, ballots from both orders, component scores, judgments and checksums. Replay uses the saved readings. Add `--local` in a fresh directory for the standalone text model. The learned probabilities estimate Reddit vote outcomes. The seven literary marks describe what the reader experienced in these particular drafts.

Run comparison aligns drafts by their dataset prompt ID. A selection starts with every story in the first run. The challenger can replace it when the two readings support the choice, the fitted confidence threshold is met, and the release has passed the independent human-fiction check. An advisory release keeps the incumbent. Omit `--select` to save just the comparison.

For a Writer change across prompts, run `writer_tuning.py` on the saved comparison. It verifies the draft and ballot digests, then writes `tuning.json` with the two readers’ agreement across both orderings, qualified choices, and changes in each literary trait. Each shared prompt contributes one result. Reader disagreements and identical drafts count as unresolved. The net preference is the challenger’s win share minus the incumbent’s over the shared prompts. The exact interval describes uncertainty across prompts. Keep `JUDGE_DATA` pointed at the same build if the runs came from an alternate dataset.

Inference uses NumPy, SciPy, scikit-learn and threadpoolctl. The full reader uses a signed-in Codex CLI. Heads using passage embeddings also use the pinned MiniLM encoder with ONNX Runtime and tokenizers. Training and source reconstruction add PyTorch and PyArrow. Exact versions are in the [frozen release](evaluations/ranker-2026-11-27/frozen.json).

## Picking the Reddit winner from a whole thread

On 80 fresh prompts with 711 qualifying stories, the seven-question Judge and the plain reader each picked the first-place story **26 times (32.5%)**. They both got 21 right, each got five the other missed, and both missed on 49. With two readings required to agree and pass the selection checks, the Judge confirmed 17 picks and got six of them right. The plain reader confirmed 33 and got 13 right. The mean uniform-random baseline was 17.8%. [Full results, ballots and replay commands](evaluations/top1-2026-11-27/REPORT.md)

Jamie also read two new drafts blind and liked both, preferring A. Both readers picked B in the primary order and A after reversal, leaving the pair unsettled. Earlier judgments, including the rejected *All My Hands* draft of *A New Body* and the change of view on the ending of *The Weight of Falling Up*, are recorded alongside their exact scope. [Personal ballot](evaluations/top1-2026-11-27/personal/human-ballot.json) · [Historical feedback](evaluations/top1-2026-11-27/personal/feedback.json)

## What it is

Four readers, each of them a model reading once, with no rules about what makes a story good.

- **The judge of two stories** (`judge-8.md`). It is handed two stories written to the same prompt. It first says which of the two was easier to follow, had more heart, made it laugh more, had talk that made more sense, was the bigger story, paid off more, and gave more of the prompt. Then it chooses the one the readers would have preferred, and says how sure it is: `sure`, `fairly` or `toss`. The seven questions are Jamie's, the first three from this week and the other four from his directions on earlier stories. (`judge.md`, with fifteen questions asked of each story on its own, is the version the sealed test was run on, and `judge-0.md` is the plain reader with no questions at all; both choose as well and say less.)
- **The judge of one story** (`reader-solo.md`). It is handed one story and its prompt. It answers fifteen questions and gives a mark out of ten for how glad it was to have read the story.
- **The retelling judge** (`retell.md`, then `judge-6.md`). One reader retells each story plainly: what happens, in order, the turn, the last beat, what each joke is, none of the writer's words. A second reader is shown the two retellings, never the stories, and chooses. It is there because the first judge follows well-made sentences and this one cannot.
- **The reader who keeps count** (`reader-notes.md`). It is handed one story and counts four things that happened to it as it read: places it was lost, stretches where its attention drifted, places it laughed or smiled, places it felt something for someone. Every place is listed. It gives no opinion beyond the same mark out of ten.

What the votes say about each of his questions, over 435 contests: the readers' story was the easier to follow 79 times in a hundred, the one with the bigger payoff 79, the one that gave more of the prompt 76, the one with more heart 75, the one whose talk made more sense 70, the one with more laughs 67, and the bigger story only 59. So six of the seven are things the site's readers reward too. Size is not: he asks for it and they do not vote for it, so it is counted on its own and nothing fitted to the votes will push a story toward it.

## How far it can be trusted

A contest is two stories on one prompt where the readers' verdict is as clean as the data allows: the winner has at least twice the votes and 20 or more, it was posted after the loser, neither story plugs its writer, and the two are about the same size. The prompts were split once into study, tuning and sealed (`dataset/splits.tsv`). The sealed contests were opened once, after the judge was finished.

| | tuning contests | sealed contests |
|---|---|---|
| judge of two stories: chose the readers' story | 123 of 152 (81%) | 103 of 135 (76%) |
| ... when it said `sure` | 42 of 45 | 44 of 46 (96%) |
| ... when it said `fairly` | 61 of 74 | 51 of 71 |
| ... when it said `toss` | 20 of 33 | 8 of 18 |
| judge of one story: higher mark went to the readers' story, where the marks differ | 96 of 127 (76%) | 92 of 117 (79%) |
| ... marks 2 or more apart | 66 of 81 | 65 of 78 (83%) |
| ... marks 3 or more apart | 46 of 53 | 41 of 44 (93%) |

So it agrees with the readers about four times in five, and it knows when it is on firm ground: a `sure`, or two marks three apart, is right more than nine times in ten. The pass mark set for the sealed test was 78% for the judge of two stories, and it got 76%; the other three marks were passed.

On the scale of the judge of one story, stories that won their contest average 5.0 and stories that lost average 3.7. A story marked 7 or more had won its contest 39 times in 47. A story marked 2 or less had lost 62 times in 73.

**The judge now in use was tested once more, on 133 contests from a part of the collection that nothing here had read** (part 1 of five; the dataset in this repository is part 0). The marks were written down before it was run, and all were reached:

| | had to reach | got |
|---|---|---|
| `judge-8.md`, its choice | 78% | 106 of 133 (80%) |
| ... when it said `sure` | 90% | 39 of 40 (98%) |
| ... when it chose the story it found easier to follow | 82% | 86 of 104 (83%) |
| ... which is higher than when it chose the harder one (16 of 25) by | 15 points | 19 points |
| the reader who keeps count, alone: its mark, with its counts to settle a level | 70% right | 96 right, 32 wrong, 5 level (72%) |
| the plain reader (`judge-0.md`), as the yardstick | | 113 of 133 (85%) |

The plain reader chose better than `judge-8` on those contests. Over all 435 contests both have read, the plain reader is right 362 times and `judge-8` 357, and they name the same story 406 times, so the seven questions do not make the choice better: they make it say more. Where the two name the same story they are right 345 times in 406 (85%).

More contests have been read since the sealed test, none of them sealed:

| | judge of two stories | retelling judge |
|---|---|---|
| 302 contests between stories of about the same size (`tune-1`, `study-2`) | 249 (82%) | 236 (78%) |
| 105 contests where one story is at least twice the other's size (`uneven-1`) | 94 (90%) | 93 (89%) |
| ... of those, the 18 where the shorter story was the readers' choice | 16 | 15 |
| when it said `sure` | 105 of 107 | 85 of 86 |

Neither judge simply picks the longer story, and both hold up where the losing story itself did well: on the 61 contests where the loser got 50 votes or more, the judge of two stories was right 51 times.

A judge that answers his questions between the two stories says more about its own choice than `sure`, `fairly` and `toss` do. For `judge-7.md`, which asks the first three, over the same 302 contests:

| | right |
|---|---|
| its choice | 243 of 302 (80%) |
| it chose the story it found easier to follow | 214 of 247 (87%) |
| it chose the story it found harder to follow | 28 of 54 (52%) |
| it said `sure`, which it only ever says of the easier one | 85 of 88 (97%) |
| all three answers name the story it chose | 103 of 115 (90%) |
| only one of them does | 24 of 45 (53%) |

For `judge-8.md`, over 435 contests with the fresh ones in: right 309 times in 360 when it chose the easier story to follow (86%), 41 in 68 when it chose the harder (60%); right 129 times in 132 when it said `sure`, 184 in 229 when it said `fairly`, and 44 in 74 when it said `toss`; right 126 times in 138 when follow, heart and laughs all named the story it chose. A choice for the story that was harder to follow is little better than a coin.

The mark out of ten is steady from one reading to the next. Two readers given the same 304 stories gave the same mark 155 times and marks within one of each other 291 times.

For comparison, the published benchmark on this same source (LitBench, 2025) reports 73% for the best untrained model judge and 78% for models trained for the job, on pairs chosen less strictly than these.

## What does not improve it

Each of these was tried on the same 152 tuning contests. None raised the score.

| change | right of 152 |
|---|---|
| the plain reader | 123 |
| the same pairs read in the other order | 123 |
| a second model as the reader | 126 |
| told what winners have, from a study of 60 contests with the votes showing | 111 |
| asked fifteen questions before choosing | 123 |
| its answers weighted by a fit to 150 other contests | 125 |
| told to read like someone scrolling the page | 121 |
| his three questions asked between the two stories first (`judge-7.md`) | 120 |
| told that some stories had been tidied since the vote | 119 |
| panels of several readers | 120 to 124 |
| its choice pooled with the marks of two solo readers | 123 |
| shown three other replies to the same prompt with their votes | 94 of 120 (the plain reader: 91 and 95 on those pairs) |
| shown three finished contests with the votes before judging | 119 |
| a third model as the reader | 116 |
| three models pooled | 125 |
| its choice pooled with the retelling judge's | 125 |
| the solo reader shown three marked stories first, to fix its scale | marks no better at ranking (74% against 71% and 73% over all pairs) |
| two or three solo readings added together | fewer level pairs, the same share right |
| a retelling that keeps every beat, in place of the short one | 114, the same as the short one |

Seven plain readings of the same 152 contests agree with each other on 116 and are right on 101 of those. On 15, one contest in ten, every reading chose the story the readers did not, whichever model read and whatever it was shown.

The lesson is the one the old pipeline taught: a rule handed to a reader gets applied in place of reading, and the result is worse. The judge is asked questions and never told answers.

## Where it goes wrong

- **The judge of two stories follows polish.** When the losing story was rewritten in better sentences, with nothing that happens in it changed, it went from 81% to 70%: it changed its choice to the rewritten loser on 17 contests and away from it on 1. Rewriting both stories brought it back to 74%.
- **So does the mark, a little.** The same rewrite adds a quarter of a mark on average. That is enough to turn close calls: ranking by mark fell from 76% to 69% when only the loser was rewritten.
- **The retelling judge does not.** With the loser rewritten before it was retold, it was right 116 times in 151 against 114 in 152 without; it moved to the rewritten loser 7 times and away from it 10. A mark taken from a retelling does not lean either (losers 4.27 and 4.29), but it is a weaker mark: seven in ten.
- **A reader of one story does not miss what is not there.** Copies of 40 of our stories were made with every joke taken out, and others with every reason to care taken out. Beside the whole story the pair judge named the damaged copy 39 and 40 times in 40. Read alone, the copies got the same mark as the whole stories (8.25 and 8.12 against 8.28), and the counting reader still found four laughs in a story with the jokes gone. Only a copy made harder to follow showed up alone, in the count of places lost (1.32 a story against 0.28), and even then the mark did not fall. Our stories have to be judged in pairs.
- **It will choose a story it has just said is harder to follow.** Jamie said the last story the old pipeline finished, *What the Town Owed Her*, was confusing and hard to follow. The counting reader, alone, lost its place in that story about four times and marked it 5 to 7, against 0.3 times and 8.35 for our plain stories read beside it, so that reading says what he said. But set against each of three earlier versions of the same story, the pair judge called it the harder to follow 18 times in 18 and chose it 18 times in 18, for its heart and its laughs. On people's contests a choice like that is right about six times in ten, against 86 in a hundred when the judge chooses the easier story.
- **The mark depends on the company.** The same 40 winning stories averaged 4.7 read among people's stories and 3.7 read among ours. Marks are comparable only between batches of the same mix.
- **It cannot place our stories against people's.** A plain model writer's stories, given the prompt and nothing else, were chosen over the people's winning stories 36 times in 40 retold and 40 in 40 as written; over the top story on prompts where that story got 500 to 2,200 votes, 24 times in 24 retold; and were marked 8 or 9 nearly every time. Either that is what those readers would have voted, or a judge that is a model rates model-made stories above their worth. Nothing in the dataset can tell which, because nothing in it was written by a model. A reader from another family of model was the first outside check (`codex.py`): Codex chose ours 23 times in 24 and 22 in 24 on the same pairs, so it is not one maker's model flattering its own. A person reading is the real check. On people's contests Codex is right 119 times in 152 where opus is right 123, misses mostly the same contests, and adds nothing to a panel. Between two of ours it confirms the choosing (the picked story beat a fresh one 47 to 15) and does not confirm the brief (it preferred the plain writer 17 to 8 where opus preferred the told one 19 to 12).
- **Its taste leans literary.** Readers who studied the contests it gets wrong, with the votes showing, agreed on the direction: it rewards sentences, voice and clever conceits and forgives a story that stops at its set-up, where the site's readers reward a story that delivers what the prompt promised, finishes, and lands its last line, and forgive rough prose. Telling it so did not help.

## How to use it

1. Never give it rules about what wins.
2. **Two stories of ours** (two ways of writing, or a draft and its revision): `versus.py between --judge judge/judge-8.md`, which has the pair read twice by different readers with the order turned round. **A win stands only where both readings choose the story and neither found it the harder of the two to follow**; `between-score` prints that count, with the doubtful wins (one reading found it harder) and the ones that are no win (both did) beside it. Easier to follow comes first because he asked for it first, because the one story he sent back failed on it, and because the votes agree. On 40 such pairs two readings agreed 34 times, and when the story they preferred was cut off part-way they changed to the other on 31 of 34. Two runs of the same plain writer came out as far apart as 22 to 10 on 40 prompts, because one run wrote the better story more often by luck: use 80 prompts or more, and set any lead against what plain against plain gives. More readings do not help with that: the same pairs read again by new readers gave 11 to 19 after 11 to 18. A story against its own revision is the sharpest comparison there is (40 of 40 on planted faults), so where a change is a revision, compare those. **Where the writer has been told what he wants, have the plain reader (`--judge judge/judge-0.md`) read the same pairs as well, and take its count as the verdict.** The seven-question judge chooses after answering his questions, and a writer told the same questions gets more from it than from a reader who is asked nothing: 57 to 13 where the plain reader said 44 to 22. The seven answers then say what changed.
3. **Choosing among several stories written to one prompt:** set them against each other in pairs with the plain reader, each pair read twice, and take the story that wins all of its readings (`versus.py pick`). On two sets of 40 prompts, a story picked that way from three beat a story written the same way 23 times to 5 by readers who took no part in the picking. A story that had won only three of its four readings did no better than one taken at random (11 to 12), so where no story wins them all, write another and read it against the best so far, twice; it takes the place if it wins both (`versus.py challenge --keep-settled`). **A prompt is settled once one story has won every reading of its latest contest.** On those 80 prompts 37 were settled at three stories, 60 at four and 73 at five. Of the 60 settled stories, 33 won both readings against the fifth draft, four lost both, 18 split, and five never faced the fifth draft. The unsettled groups went 11 to 12 and 7 to 6.
4. **His questions between two of ours** are counted by `between-score` one by one. `judge-7.md` asks only the first three: which story was easier to follow, had more heart, made it laugh more. On people's contests the readers' story is the easier one to follow 81 times in a hundred, has more heart 72 and more laughs 68. Between two of ours its answer on laughs holds from reading to reading (33 of 37); on heart and on follow it holds about seven times in ten. Each answer finds its own fault. Copies of 40 of our stories were made with one thing damaged, one fault for each of his seven questions: the jokes taken out, the heart taken out, the story made harder to follow, the dialogue made to make less sense, the stakes shrunk to an everyday matter, the ending changed so it no longer pays off, the story moved off what the prompt promised. Beside the whole story, the question for that fault named the whole story 39 or 40 times in 40 for every one of the seven, and the whole story was chosen 279 times in 280. Against a different story on the same prompt, a damaged copy that had been winning 11 times to 18 won 6 to 28 without its jokes, 8 to 24 without its heart, 6 to 26 when harder to follow, 6 to 27 when smaller, and 0 to 40 when its dialogue stopped making sense. Jokes, heart, follow and size each move their own answer and little else; dialogue moves nearly all of them. Read these counts beside the choice, because the choice itself is made mostly on what happens in the story: with every joke gone from one side it moved only from 11 to 18 to 6 to 28.
5. **Two stories in different states** (one polished, one not): the retelling judge, both retold by the same instructions.
6. **A story of ours against people's stories** tells nothing yet: the judge says ours every time. Do not use it as a measure of the writer.
7. A `sure` stands. A `fairly` is a lean, right about four times in five. A `toss` is no verdict.
8. The mark out of ten cannot rank our stories (nearly all get 8 or 9), does not fall when one is damaged, and shifts with what else is in the batch. Use it on people's stories, where marks 2 or more apart are right more than four times in five.
9. **The counts** (`versus.py alone … --judge judge/reader-notes.md`) are for two things. On people's stories, laughs and cares less places lost and drifted chooses as well as the mark does (each right about four times in five where it chooses, over 302 contests), and the mark with the counts to settle a level is the best reading of one story alone: right 230 times, wrong 61, level 11, where the earlier solo reader was right 200, wrong 54, level 48. On ours, the count of places lost is the one thing a reading alone can be trusted for, and its list of those places is something a writer can act on. A run's averages hold from one reading to the next (laughs 5.45 then 5.33 a story, places lost 0.20 then 0.20). Line for line, our plain stories have far fewer places lost than the people's, as much to care about as the stories readers chose, and no more laughs than the stories they passed over.
10. **Following along, on the story that was chosen:** have two counting readers read it cold, then give an editor the story and their own notes of where they lost the thread, to mend those places and nothing else (`versus.py repair … --with judge/repair-lost.md`). Two readers who saw nothing of each other name the same place in most stories where both stop, and the commonest is a number, date or count that does not agree with another in the story. On 35 such stories the repair changed seven words at the median, and fresh readers then lost the thread 0.33 times a reading against 0.61 in the same stories as written, with laughs, cares and the mark unchanged. An editor asked to find such places without the readers' notes finds almost none. What the repair does not reach is a story whose own device is hard to hold in the head. Have two checkers read it as well (`versus.py alone … --judge judge/check-figures.md`): they list every place the story disagrees with itself about a count, an age, a date, a time or a name, which readers stop at only some of the time. About half of 80 chosen stories had such a place. Before repair, the two checker rounds reported 43 and 41 clashes, flagging 41 distinct stories between them. After repair, fresh checkers reported six clashes in six stories. One of those stories was newly flagged. Determining whether the edit introduced that issue requires checking the changed passage.
11. The dataset's stories are other people's writing. Rewritten and retold copies of them are made only to test the judge, stay under `tmp/`, and are never committed or used in anything we write.

## Running it

Everything goes through `python3 judge/contests.py`; run it with no arguments for the commands. A run lives under `tmp/judge/<run>/` (pairs, hand-offs, answers) and its key, which no judge is given, under `tmp/judge-held/<run>/`.

    python3 judge/contests.py draw  my-run --split tuning --n 60 --level     # contests, no votes showing
    python3 judge/contests.py batch my-run --judge judge/judge.md --per 8    # hand-offs for the judge of two stories
    python3 judge/contests.py solo  my-run --judge judge/reader-solo.md      # hand-offs for the judge of one story
    python3 judge/contests.py score my-run
    python3 judge/contests.py three my-run                                   # judge-7's answers against the votes
    python3 judge/contests.py solo-score my-run --weights judge/weights-2.json

    python3 judge/contests.py treat   my-run --with judge/retell.md --name retell      # hand-offs for the retellers
    python3 judge/contests.py variant my-run-tb my-run --kind retell --who both        # the same contests, retold
    python3 judge/contests.py batch   my-run-tb --judge judge/judge-6.md --per 10      # hand-offs for the retelling judge

    python3 judge/versus.py prompts base-9 --from my-run --n 40 --model opus           # hand-offs for our writer
    python3 judge/versus.py prompts told-9 --from my-run --n 40 --skip 40 --model opus --brief tmp/writer/briefs/told.md   # the next 40 prompts, with a paragraph added to what the writer is told
    python3 judge/versus.py retell  base-9                                             # retell what it wrote
    python3 judge/versus.py deal    base-9                                             # ours against theirs, every way
    python3 judge/versus.py score   base-9
    python3 judge/versus.py between try-1 base-9 base-10 --judge judge/judge-8.md      # two of our runs, read twice
    python3 judge/versus.py between-score try-1
    python3 judge/versus.py edit base-9 --with judge/fault-nojokes.md --name nojokes   # a copy of a run with a known fault planted
    python3 judge/versus.py pick best-9 try-1 try-2 try-3                              # a run made of the story that won most readings on each prompt
    python3 judge/versus.py between try-4 best-9 told-12 --judge judge/judge-0.md       # a newly written story against the best so far
    python3 judge/versus.py challenge best-10 try-4 --keep-settled                     # it takes the place where it won both readings; settled stories stay
    python3 judge/versus.py alone notes-9 base-9 base-10 --judge judge/reader-notes.md  # our stories read one at a time, counted
    python3 judge/versus.py alone check-9 best-10 --judge judge/check-figures.md        # the same stories to a checker of facts that disagree
    python3 judge/versus.py repair best-10 --notes notes-9 notes-10 check-9 --with judge/repair-lost.md --name fixed   # hand-offs for an editor: only the places those readers and checkers listed
    python3 judge/versus.py alone notes-11 best-10 best-10-fixed --judge judge/reader-notes.md --edited-of best-10-fixed   # the repaired stories and the same stories as written, to fresh readers
    python3 judge/versus.py alone-score notes-9

    python3 judge/codex.py my-run judge-0-codex                                        # a dealt batch read by Codex

Each hand-off is given to a fresh agent, on opus, with one line: `Your instructions are in the file <hand-off>. Read it and do exactly what it says. It is the whole of your instructions.` No more than 20 run at once.

## The files

| file | what it is |
|---|---|
| `judge-8.md`, `reader-solo.md` | the judge of two stories and the judge of one |
| `judge-0.md` | the plain reader of two stories, with no questions: the yardstick, and the one to use when only the choice is wanted |
| `judge.md` | the fifteen-question judge of two stories that the sealed test was run on |
| `retell.md`, `judge-6.md` | the retelling judge: the reteller's instructions and the chooser's |
| `contests.py` | draws contests, deals them, scores them, and makes the rewritten and retold copies |
| `versus.py` | sets stories of ours beside the people's on the same prompts, and two runs of ours beside each other |
| `codex.py` | has the Codex CLI read a dealt batch, so a second family of model can be compared |
| `weights-2.json` | the weight the votes give each question, fitted on 150 study contests |
| `polish-restyle.md`, `polish-copyedit.md` | instructions for the editors in the polish test |
| `judge-7.md` | the plain judge with his first three questions asked between the two stories; `judge-8.md` grew from it |
| `reader-notes.md` | the reader who keeps count of places lost, drifted, laughed and cared |
| `check-figures.md` | the checker who lists every place a story disagrees with itself about a checkable fact |
| `repair-lost.md` | instructions for the editor who mends only the places readers lost the thread and checkers found a clash |
| `fault-nojokes.md`, `fault-noheart.md`, `fault-nofollow.md`, `fault-talk.md`, `fault-small.md`, `fault-payoff.md`, `fault-prompt.md` | instructions for the editors who plant a known fault in a copy of our stories, to check the judge's answers find it |
| `judge-0.md` to `judge-5.md` | the versions that were tried (`judge.md` is `judge-2.md`; `judge-0.md` is the plain reader `between` uses) |
| `retell-full.md`, `reader-solo-ref.md`, `reader-solo-retold.md` | tried and not kept: a fuller retelling, a solo reader shown marked stories, a solo reader given retellings |
| `study-1.md`, `study-3.md` | instructions for the readers who studied contests with the votes showing |
| `story-reader.md` | a slimmer agent for the readers, optional: copy it to `.claude/agents/` to use it |
| `LOG.md` | what was tried, in order, and what each thing showed |
