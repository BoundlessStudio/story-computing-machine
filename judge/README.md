# The judge

Jamie, 26 November 2026: "you need to build the best story judge ever based on the dataset if it correctly judge the dataset then we can use it judge our work."

The judge is built from the dataset and was tested against the readers' votes in it. `judge/LOG.md` has the whole trail. This page says what the judge is, how far it can be trusted, and how to use it.

## What it is

Two readers, both of them a model reading once, for pleasure, with no rules about what makes a story good.

- **The judge of two stories** (`judge.md`). It is handed two stories written to the same prompt. It answers fifteen questions about each, chooses the one the readers would have preferred, and says how sure it is: `sure`, `fairly` or `toss`.
- **The judge of one story** (`reader-solo.md`). It is handed one story and its prompt. It answers the same questions and gives a mark out of ten for how glad it was to have read the story.

Jamie's three questions come first in both and are in every report: could I follow it, does it have heart, did it make me laugh. The votes back all three. In contests the readers' choice was the easier story to follow about four times in five where the two differed, and had more heart and more laughs about three times in four.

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
| told that some stories had been tidied since the vote | 119 |
| panels of several readers | 120 to 124 |
| its choice pooled with the marks of two solo readers | 123 |
| shown three other replies to the same prompt with their votes | 94 of 120 (the plain reader: 91 and 95 on those pairs) |
| shown three finished contests with the votes before judging | 119 |
| a third model as the reader | 116 |
| three models pooled | 125 |

Seven plain readings of the same 152 contests agree with each other on 116 and are right on 101 of those. On 15, one contest in ten, every reading chose the story the readers did not, whichever model read and whatever it was shown.

The lesson is the one the old pipeline taught: a rule handed to a reader gets applied in place of reading, and the result is worse. The judge is asked questions and never told answers.

## Where it goes wrong

- **It is swayed by polish.** When the losing story was rewritten in better sentences, with nothing that happens in it changed, the judge of two stories went from 81% to 70%: about one clear contest in nine changed hands on prose alone. Rewriting both stories brought it back to 74%, and its `sure` to 31 right of 32. A story of ours has those sentences for free, so set beside a story as a person posted it, the judge would favour ours for a reason the votes do not support.
- **The judge of one story is hardly swayed.** The same rewrite moved its mark by 0.2 on average and did not move its answers on follow, heart, laugh, the hook or the ending.
- **Its taste leans literary.** Readers who studied the contests it gets wrong, with the votes showing, agreed on the direction: it rewards sentences, voice and clever conceits and forgives a story that stops at its set-up, where the site's readers reward a story that delivers what the prompt promised, finishes, and lands its last line, and forgive rough prose. Telling it so did not help.

## How to use it

1. Never give it rules about what wins.
2. Use the judge of two stories only on two stories in the same state: two of ours, or two as people posted them, or ours against a person's story that our writer has first rewritten (`polish-restyle.md`).
3. Its `sure` stands. Its `fairly` is a lean, right about three times in four. Its `toss` is no verdict.
4. A story with no rival, and ours against people's stories as posted, go to the judge of one story. Allow 0.2 of a mark for polish. Marks less than 2 apart do not separate two stories.
5. The dataset's stories are other people's writing. Rewritten copies of them are made only to test the judge, stay under `tmp/`, and are never committed or used in anything we write.

## Running it

Everything goes through `python3 judge/contests.py`; run it with no arguments for the commands. A run lives under `tmp/judge/<run>/` (pairs, hand-offs, answers) and its key, which no judge is given, under `tmp/judge-held/<run>/`.

    python3 judge/contests.py draw  my-run --split tuning --n 60 --level     # contests, no votes showing
    python3 judge/contests.py batch my-run --judge judge/judge.md --per 8    # hand-offs for the judge of two stories
    python3 judge/contests.py solo  my-run --judge judge/reader-solo.md      # hand-offs for the judge of one story
    python3 judge/contests.py score my-run
    python3 judge/contests.py solo-score my-run --weights judge/weights-2.json

Each hand-off is given to a fresh agent, on opus, with one line: `Your instructions are in the file <hand-off>. Read it and do exactly what it says. It is the whole of your instructions.` No more than 20 run at once.

## The files

| file | what it is |
|---|---|
| `judge.md`, `reader-solo.md` | the judge |
| `contests.py` | draws contests, deals them, scores them, and runs the polish test |
| `weights-2.json` | the weight the votes give each question, fitted on 150 study contests |
| `polish-restyle.md`, `polish-copyedit.md` | instructions for the editors in the polish test |
| `judge-0.md` to `judge-4.md` | the versions that were tried (`judge.md` is `judge-2.md`) |
| `study-1.md`, `study-3.md` | instructions for the readers who studied contests with the votes showing |
| `story-reader.md` | a slimmer agent for the readers, optional: copy it to `.claude/agents/` to use it |
| `LOG.md` | what was tried, in order, and what each thing showed |
