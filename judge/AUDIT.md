# Audit of the creative-writing judge

27 November 2026 · Reviewed the three judge commits after `7da27e38` through `3f08a3b6`.

**Claude built a useful second reader. The evidence supports using it to flag problems in drafts. Automatic selection of the story Jamie will enjoy needs revision and a direct test.** The active judge is an existing model prompted with seven questions. The dataset supplied examples, feedback on prompt variants, and a benchmark. The separately fitted question weights are optional and play no part in the active pairwise choice. [Pairwise instructions](judge-8.md) · [Fitted weights](weights-2.json) · [Evaluation history](LOG.md#2026-11-26-steps-2-and-3-versions-of-the-judge-all-on-tune-1)

The follow-up repaired the scoring and selection commands and tested whole-thread selection on a new shard. Both readers retrieved 26 of 80 Reddit winners. Jamie also supplied a blind choice between two fresh drafts. [Follow-up evidence and replay](evaluations/top1-2026-11-27/REPORT.md)

## What the vote tests establish

Claude reported **103/135 (76.3%)** for the original fifteen-question judge on its sealed test, below the 78% target. On a fresh shard, the current seven-question judge reached **106/133 (79.7%)** against the same target. A plain reader asked only to choose reached **113/133 (85.0%)** on those same pairs. The seven questions add an explanation of the choice. These results show no gain in choosing the vote winner. The current judge called 40 of the 133 pairs `sure` and was right on 39. From the reported counts, the 95% Wilson intervals are 72.1–85.7% for all 133 and 87.1–99.6% for the 40 confident calls. The pooled 435 includes study and tuning contests. [Sealed and fresh results](README.md#how-far-it-can-be-trusted)

I matched **all 43,897 local story texts** across **5,122 prompts** to the public first shard after the builder's cleaning, checked each rank, vote score and posting-time offset, and reproduced all split assignments. On the fresh shard I reproduced 786 sealed prompts and 136 eligible contests before cross-shard exclusions. Three normalized titles also occur in the full first shard, consistent with the reported 133. The original model ballots and exact pair manifests are absent from this checkout, so the numbers of correct model choices remain independently unverified. [Public source collection](https://huggingface.co/datasets/euclaise/WritingPrompts_preferences) · [Dataset builder](../dataset/build.py) · [Fresh-test record](LOG.md#2026-11-27-the-fresh-test-run-once-fresh-1)

## Findings and proposed fixes

### 1. The benchmark measures clear pairwise preferences. The writer needs to find a favorite.

A contest requires the higher-scoring story to have earned at least twice the votes and at least 20 votes, to have appeared later, and to pass the text and size filters. One pair is drawn per qualifying prompt. In the original sealed split, **135 of 785** prompts qualified. Only **55 of those 135** could supply any eligible pair containing the first-place story. Only **21** could supply a first-place versus runner-up pair. Those are upper bounds on what the judge actually saw. The test establishes agreement on selected pairs and leaves open how often the judge can pick the winner of a whole thread or distinguish two strong drafts. Keep the pair result and report a separate first-place retrieval test, with a plain-reader baseline on the same threads. [Contest eligibility](contests.py#L170) · [Pair sampling](contests.py#L539)

The seven trait percentages also need their denominators. On the 302 study and tuning pairs, for example, the higher-voted story was the one the model identified as having more heart in **178 of 246** comparisons where it named a side. It called the other 56 level. This measures agreement between a model's description and Reddit votes. Readers never labeled which story had more heart or why they voted. Report wins, losses and ties per trait. [Trait counts](LOG.md#2026-11-27-four-more-questions-from-his-own-earlier-words-judge-8) · [Trait scoring](contests.py#L930)

### 2. The audit found personal feedback that the evaluation missed.

The log says only one story has Jamie's verdict on record. On that story, the seven-question judge chose the final version over the original and the restored version on **12 of 12 readings**. It never named the final easier to follow, the very issue Jamie raised. His feedback was a rejection of the final version. The pairwise comparisons came from the model. There are other usable observations. Jamie explicitly rejected *A New Body*, and commit `630df243` identifies the removed draft in its parent. On *The Weight of Falling Up*, Jamie recorded disliking one version and liking the later ending, with a specific reservation. These are different kinds of feedback and should keep their original meanings. [Judge's account](LOG.md#2026-11-27-four-more-questions-from-his-own-earlier-words-judge-8) · [A New Body](../stories/a-new-body/prompt.md) · [The Weight of Falling Up](../stories/the-weight-of-falling-up-rune-shoes/prompt.md)

The planted faults are a sensible control. The log reports that the intact draft won 279 of 280 comparisons across seven alterations of the **same 40 base drafts**. That tests whether a judge notices deliberately damaged writing. When two plausible generated drafts were compared, even the model families disagreed about a writer change. Opus favored the briefed writer 19–12 and Codex favored the plain writer 17–8 on the same 40 prompts, with the other decisions split. The judge instructions also tell both models that Reddit readers actually voted and one story won by at least two to one, including when the drafts have never been posted. [Fault experiment](LOG.md#27-november-2026-the-last-two-planted-faults-payoff-and-the-prompt-fault-payoffmd-fault-promptmd) · [Cross-model comparison](LOG.md#27-november-2026-a-reader-from-another-family-codex-and-the-repair-read-twice) · [Instructions given to the reader](judge-0.md#L3)

Match historical feedback to exact draft revisions for development checks. For the decisive test, freeze the judge and have Jamie read fresh, anonymized pairs of plausible drafts in randomized order. Record overall preference, ease of following and ties before revealing either model's verdict. Compare both judges on the same pairs and report the fraction of all pairs each can decide. For generated drafts, ask for a preference prediction and allow a genuine tie.

### 3. The original evaluation cannot be replayed from the repository.

Run keys, pair assignments, exclusions and ballots live in ignored temporary directories. The committed log contains aggregate results. Rerunning the all-eligible `tune-1` draw with the documented filters gives **153**, while the historical run scored **152**. The current sampler removes a duplicated story pair from prompt `s0-005300` and still has two valid alternatives for that prompt. The log records that one original contest was dropped. The pass marks and outcomes also first appear together in Git for each test, so Git alone cannot establish when the marks were set. Retain a small, story-free manifest of stable IDs, ranks, exclusions, presentation order, model and prompt versions, raw choices, confidence and trait answers. Save the pass marks before collecting ballots and generate the published tables from that record. [Run storage](contests.py#L206) · [Ignore rules](../.gitignore) · [Sampling logic](contests.py#L553) · [Tuning record](LOG.md#2026-11-26-step-0-again-the-plain-judge-on-the-standard-tuning-set)

### 4. The scoring and selection commands can produce wrong decisions.

I reproduced each result below with known answers in an isolated copy of the committed code. These are defects in supported paths. The historical ballots would be needed to determine whether any affected a published total.

- **Reversing the display order inverts the detailed score.** Two correct ballots on a flipped deal scored **2/2** with `score` and **0/2** with `three`. The detailed scorer compares display-side choices and trait answers directly with the original key. Normalize both through the same mapping used by the ordinary scorer. [Detailed scorer](contests.py#L919) · [Ordinary scorer](contests.py#L698)
- **Different prompts can be entered as one contest.** Two independent draws both had a local `p001`. One was a tower prompt, the other a garden prompt. `between` placed both drafts under the tower prompt. Join on the source prompt ID from each run and report unmatched prompts. [Pair construction](versus.py#L381)
- **A rejected choice can become the settled winner.** On a seven-question comparison, both readings chose the challenger with `toss` confidence and both said it was harder to follow. `between-score` printed “no win”. `challenge` promoted and settled it. Separately, two ballots omitting the `follow` field earned a win that stood. Define eligibility once, distinguish missing feedback from `same`, and apply the declared policy in both reporting and selection. [Win tiers](versus.py#L829) · [Promotion](versus.py#L507)
- **Previously settled stories can disappear.** An incumbent held two prompts, one already settled. Comparing a newcomer only on the open prompt and running `challenge --keep-settled` produced a one-story output. Start from the incumbent's full set and update the prompts with complete decisions. [Challenge output](versus.py#L503)
- **The published solo tie-break is missing from the scorer.** Two equal `glad` marks with counts clearly favoring the vote winner were reported as a tie. The parser kept only `glad` and discarded numeric `lost`, `drift`, `laugh` and `care`. Implement the documented tie-break and report right, wrong and level counts directly. This affects the ability to reproduce one of the five fresh-test pass marks. [Solo parser and scorer](contests.py#L431) · [Reported pass mark](README.md#how-far-it-can-be-trusted)
- **Two normal entry points fail, and an incomplete ballot can pass validation.** The Codex `--dry` command failed on a generated Windows hand-off because its parser assumes absolute paths starting with `/`. A one-contest solo run with the default batch size failed while placing the second story. The Codex completion check also accepted an unfilled `PAIR` template. Support native paths, open a second batch when the stories must be separated, and validate the required fields before accepting a completed ballot. [Codex input and completion checks](codex.py#L38) · [Solo batch allocation](contests.py#L396)

### 5. Several published claims need narrower wording.

- **Some prompt instructions never reach the judge.** The inherited builder reads the post title and omits the post body. Of the 5,122 retained posts, **483** have a nonempty body after excluding removal markers. Some are thanks or later comments. Others change the task. For example, the body of `s0-048503` explicitly lets the characters identify each other through their actions, while the title specifies conversation. Preserve original task instructions separately from later feedback when evaluating prompt fidelity. [Extraction code](../dataset/build.py#L258) · [Local index entry](../dataset/index.tsv#L4692) · [Source collection](https://huggingface.co/datasets/euclaise/WritingPrompts_preferences)
- **The “33 to 4” selection result omits part of the comparison.** Of 60 stories settled by round four, 33 beat the fifth draft on both readings, four lost both and 18 split. Five previously settled stories that lost to the fourth draft were never compared with the fifth. Report all four counts and evaluate the exact selection policy on every eligible prompt. [Selection log](LOG.md#27-november-2026-writing-another-story-until-one-settles-challenge-and-repairing-the-places-readers-lost-the-thread-repair)
- **The claim that repair introduced zero factual errors exceeds the evidence.** Fresh checkers flagged six stories after repair, including one previously unflagged story. A newly flagged issue could be an old error newly noticed or an error introduced by the edit. Adjudicate the changed passages before claiming zero introduced errors. [Repair log](LOG.md#27-november-2026-a-checker-for-facts-that-disagree-and-the-repair-given-both-lists-check-figuresmd)
- **The external benchmark uses a different test set.** The cited LitBench figures of 73% and 78% are accurate. LitBench used the older Hugging Face collection for training and built its 2,480-pair benchmark separately from Reddit posts dated 2023 onward. A comparison of the judges' performance requires running them on the same pairs. [LitBench, sections 3.1–3.3](https://aclanthology.org/2026.eacl-long.362.pdf)

## Verification scope

The working tree already showed `dataset/table.jsonl.gz` as deleted. I used its committed Git blob for the audit. I checked both public shards used in the historical tests and exercised the command-line failures above with fixtures. Historical per-ballot verification is **partial**. The project change from this audit is this report.

<details>
<summary>Inputs and reproduction notes</summary>

The audited Git revision is `3f08a3b621992a4a1bae68ea5f8491cdbd680513`. Its dataset table is Git blob `e0f5febe08a6a0de93c7cd0a9ae1200d42e73d79`. The SHA-256 hashes of the public Parquet inputs were `d17cd265d4c9ddd0f7ae91a4955a42ccffd14704bce79413798596734d1fdb54` (shard 0) and `68dc8df091c6deada66c9e199912a7b995f9ce59f4a4e7181aefdc35ee293cd9` (shard 1).

For the top-two count, group eligible, nonduplicate pairs by sealed prompt ID and count each prompt once if its candidate set contains ranks 1 and 2 together. For the tuning replay, the command in an isolated copy was `python judge/contests.py draw tune-1 --split tuning --n 999 --level --seed 1`. For the order test, the fixture used a two-pair deal with `--flip`, filled in the displayed winning side on every `PAIR` and `CMP` line, then scored the same files with `score` and `three --name` under the flipped label.

</details>

<details>
<summary>Review coverage by category</summary>

Each count gives the number of scoped items with an observed defect over the total included in that category. The review selected decision-critical claims and code paths. The counts describe that selection, and the categories overlap.

### Usefulness and presentation

| Category | Observed defects | Assessment |
|---|---|---|
| Usefulness for the intended decisions | 2 / 4 | Filtered pair prediction and fault detection have tests. Whole-thread ranking and personal draft selection need direct tests. |
| Clarity of the claims | 2 / 4 | The detailed results distinguish judge versions. Trait percentages and the settled-story headline need their full denominators. |
| Visual and interaction consistency | N/A | The work consists of command-line programs and Markdown. |

### Analytical correctness and robustness

| Category | Observed defects | Assessment |
|---|---|---|
| Source authority and confidence | 2 / 5 | Source votes reconcile. The input omits post bodies, and the evaluation overlooks existing personal feedback. Both historical ballot sets are unavailable here. |
| Value and scoring accuracy | 2 / 6 | Headline rate arithmetic reconciles. The flipped-detail scorer and the solo tie-break failed known-answer checks. |
| Within-chart agreement | N/A | The experiments use tables and prose. |
| Evidence available for replay | 3 / 4 | Source data can be checked. Both historical accuracy tests and the original tuning draw lack complete run records. |
| Consistency across code and reports | 3 / 3 | The personal-feedback claim, win policy and solo tie-break conflict with the archived feedback or implementation. |
| Input and decision controls | 9 / 10 | Dataset split and eligibility checks passed. Nine selected scoring, selection, input or execution controls exposed the defects described above. |
| Support for conclusions | 3 / 5 | The plain baseline and fault controls are informative. Personal calibration, trait attribution and the settled-story claim need stronger or more complete support. Original fault ballots are unavailable. |

</details>
