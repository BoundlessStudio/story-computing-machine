# The pipeline, judged against the prompt collection

26 November 2026. Jamie, after reading the first run's story and finding it confusing: "i think you should be judging the pipeline against the existing data source of Writing Prompt; that the best way to test if the pipeline is working". This note is what that test found the first time it was run. The short version: the judges are sound, the pipeline is not. Its story lost to one writer working alone, five judges to none.

The script is `research/writingprompts/bench.py`. Its working files are under `tmp/bench/set-1/` and `tmp/bench-held/set-1/`, which Git ignores. The set was drawn by dice (seed 20261126) from the 5,122 prompts in `shelf/writingprompts/table.jsonl.gz`: thirty pairs of human stories to test the judges, and six prompts to write to.

## 1. The judges against the votes

A pair is the top-voted story for a prompt and a story of about the same length (within a quarter) that was posted before it and got a quarter of its votes or fewer. Only 121 prompts in the table have such a pair. The pipeline's own chooser (`pipeline/choose.md`, holding `taste.md`) was handed thirty of them unlabelled, in an order set by dice, six pairs to a judge, and asked which story it would rather have read.

It chose the story the readers chose in **25 of 30 (83%)**. With thirty pairs the true rate is somewhere between 66% and 93%, and a coin does that well about once in six thousand tries. It did not lean toward whichever story came first (it chose story one 10 times; the top story was first 11 times). A published test of model judges on pairs like these found the best of them right 73% of the time; these pairs have a wider gap in votes, so they are easier.

So a chooser's preference between two stories means something. That was not known before today.

## 2. The reader who stops, tried on stories people followed

The reader who stops was added after the first run, with a gate set by guess: the first page clear, nothing told late, nothing never told, three things pieced together at most. It was run on the six top-voted stories for the drawn prompts, cut into parts the same way.

| story | words | votes | pieced | never | late | twice | first page |
|---|---|---|---|---|---|---|---|
| top-voted | 518 | 126 | 5 | 1 | 0 | 6 | missing one thing |
| top-voted | 614 | 418 | 3 | 0 | 1 | 4 | clear |
| top-voted | 707 | 613 | 2 | 0 | 0 | 4 | clear |
| top-voted | 1,128 | 198 | 6 | 0 | 3 | 13 | missing one thing |
| top-voted | 1,138 | 1,004 | 10 | 2 | 1 | 11 | clear |
| top-voted | 1,193 | 431 | 6 | 1 | 2 | 12 | missing one thing |
| the one-writer story (below) | 1,098 | | 5 | 0 | 0 | 2 | missing one thing |
| "The One Who Stays", second run | 3,895 | | 8 | 0 | 4 | 24 | missing one thing |
| "What the Town Owed Her", as Jamie read it | 3,869 | | 18 | 0 | 4 | 27 | missing two things |

**The guessed gate failed five of the six top-voted stories.** A reader told to mark everything it had to put together marks a great deal in stories people follow without trouble: one report listed "the ship has screens, so it is a ship with machines" as pieced together. The gate was measuring the reader's strictness.

The gate is now `tools/follow.py`: a story is not clear when it asks more of the reader, on any count, than every one of the six did. The counts are totals. I first compared them per 1,000 words and that was wrong: per 1,000 words the story Jamie could not follow sits inside the top-voted range on every count, and so does the second run's story, which five judges called hard to follow. As totals both are outside it and the one-writer story is inside. A reader's patience is spent over the whole story and is not renewed every thousand words.

That is three stories with a verdict and six without a fault, and one reader's counts move by a few between runs. The rule fits what there is. It is not proven.

## 3. The floor: one writer, one pass

For each of the six prompts one writer (the model the pipeline writes with, at the same effort) was handed the prompt, `taste.md` and the length to aim for, and wrote a story in one pass. Nothing planned it, checked it or revised it. Each cost about 85,000 tokens and ran 970 to 1,100 words.

Set blind against the top-voted story for the same prompt, **the one-writer story was chosen six times of six.**

Either one pass of this model really does beat the story Reddit put first (those are written in an hour by whoever got there early), or a model judging a model's prose against a person's leans to the model, which the published studies say it does. From here the two cannot be told apart. Either way, "beats the top-voted story" is a bar that no pipeline is needed to clear. The pipeline's story also beat the top-voted story, two judges of two, and that tells us nothing.

The comparison that can show whether the pipeline is working is its story against the one-writer story for the same prompt. Both are machine-written, so whatever lean the judges have cancels.

## 4. The pipeline against the floor

The first drawn prompt was run through all six stages:

> [WP] When a person turns 20 they are given the opportunity to choose how many more years they want to live; however, the shorter a life chosen the more enjoyable it is while the longer a life chosen the more unbearable it will be. You have chosen to be immortal.

It came out as "The One Who Stays": a city where everyone picks a short sweet life, a dragon who burns it every hundred years and is the last person who chose forever, and a copyist who chose forever to be the one who stays with him. Take 4 of five, voice a of three, both chosen by two readers who agreed. Four scenes, 3,895 words. Seventy-three agents and about 8.0 million tokens that could be metered, plus sixteen continued messages in the table read at 80,000 to 89,000 each: about 9.3 million in all. The one-writer story for this prompt cost 83,806.

Five new judges were each handed the two stories, blind. **All five chose the one-writer story.** All five gave the same reason for putting the pipeline's story second: its rules pile up and change, and the dragon's terms in the middle are hard to follow on one reading. One wrote that it is "the kind of story the user has sent back as 'confusing'". Three singled out the naming of the dragon as the best moment in either story, and three said the sister was the better-written character or had the better dialogue. Of the one-writer story they said that its rules are few and set out early, and that its ending is the prompt's own rule turned into the winning move; its weakness, four of them said, is that the climax is told in summary.

One prompt is one prompt. But it is five judges to none, the judges agree with readers five times in six, their reason is the reason Jamie gave for the first story, and the pipeline's own last chooser named the same passage ("the middle logic") as the weakest thing in the version it kept.

## What the run shows about why

- **Every check added, and nothing took away.** The first plan was three scenes, eight steps and 1,350 words. Two rounds of twenty-eight tests and a plan reader later it was four scenes, thirteen steps and 2,260 words. Each failed test was answered with another rule, another step or another exchange: the midsummer dates, the take-back seen working, the dragon's reasons, the second fire. The aim was 600 to 900.
- **Scenes ran past their cards, and every mend ran further.** The four scenes were budgeted at 560, 540, 520 and 640 words and accepted at 1,065, 803, 765 and 849. A mender is told to act on its notes and cut nothing else, so each mend added: 925 to 1,003 to 1,065 in scene 1. Stage 5 added 400 more. The story is 1.7 times its plan, 2.9 times its first plan and more than four times the aim. The length fix made after the first run (170 words a step) did not hold: this came to about 300.
- **Every blind choice inside the pipeline kept the later version.** The revised plan, both rounds of revision and the last pass were each preferred to what came before. Those choices are sound as far as they go: between two versions of the same complicated story, the one that explains itself more is better. But the complication is never put up against a plain story after stage 1, so nothing inside the pipeline can see what the five judges saw at once.
- **The card can order the writer to hide the centre of the story.** Scene 4's card said `Holds back: why she turns`. The chooser asked for the reason to be said; the mender said it; the checker failed the scene for giving away what the card holds back; the next mender took it out. `pipeline/4-scene.md` says to hold back what will happen and never what is going on, and no plan test catches a card that breaks that.
- **The table read stopped short.** The two sisters used all six turns each arguing under the gate and never reached the dragon. The version written from it was still chosen blind, as was the short-read version of scene 3: two for two.
- **The reader who stops said "clear" and was wrong**, under the per-1,000-words rule I had just written. Under totals it says not clear, for things told late and places read twice.

## Faults mended during the run

- `tools/handoff.py` made the second writer of every twice-written scene wait for a read, though only a heavy scene has one. A full scene could not be started. It now reads the scene's weight from the outline.
- The follow gate, as above: `tools/follow.py` and `tools/follow_norms.json`.
- `pipeline/choose.md` has a sixth kind of choice, two stories written to the same prompt by different people, so that the benchmark uses the chooser the pipeline uses.

## What this does not show

- One prompt has been through the whole pipeline against the floor. The other five drawn prompts have a one-writer story waiting and no pipeline story.
- The judges are one model. Five of them agreeing is one opinion held firmly, not five opinions.
- The judges were tested on pairs of human stories with a wide gap in votes. Two machine stories may be closer, and they may judge those less well.
- Votes are what one site's readers liked on one day. The judges also hold `taste.md`, which is Jamie's taste and not Reddit's; they agreed with Reddit anyway.
- Nobody has read the two stories but machines. Jamie's reading of them is the only check on all of the above.

## What follows

The pipeline should be rebuilt from the floor up, one stage at a time, keeping a stage only if a story made with it beats a story made without it. That can be done cheaply, because every rung is one writer and a few judges, not a full run:

1. the floor: prompt and `taste.md` (done for six prompts);
2. the floor, written twice, one chosen blind;
3. one writer handed the chosen take;
4. one writer handed the first plan, before any check;
5. one writer handed the plan after its checks;
6. the above with one reader and one revision.

Each rung on the six drawn prompts is about a million tokens with its judging. The first rung that loses to the one below it is where the damage starts. On today's evidence I expect it to be the plan checks, and I have been wrong about this pipeline often enough that it should be measured and not assumed.

## What it cost

| | agents | tokens |
|---|---|---|
| the benchmark: six one-writer stories, eight readings by the reader who stops, thirteen judges | 27 | 2.4 million |
| the pipeline run, metered | 73 | 8.0 million |
| the table read's continued messages, estimated | | 1.3 million |

Stage 4 was 3.1 million of the run and stage 5 was 2.6 million. The slim agent types in `agents/` were not available in the session, so every agent started at about 77,000 tokens. With them the run comes to under half as much by arithmetic, which is untested, and it would have lost all the same.
