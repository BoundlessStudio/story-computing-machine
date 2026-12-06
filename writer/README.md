# The Writer

The Writer develops competing stories from the original prompt. Its plain reader picks an individual favorite. Before filing the winner, a second reader checks whether another finalist honors the prompt and takes a different route from the last twenty stories selected for other prompts. It compares the predicament the writer invented, what the characters do, and what the ending costs them. A requested sea voyage or rescue can win on its own terms.

On twenty matched prompts and the same 66 finished finalists, repeated plot pairs identified in both reading orders fell from seven to two. Both blind book readings preferred the new collection. Ten winners changed. In isolation, the plain reader preferred six of the previous winners and split on the other four. [Selection results](evaluations/collection-selection-2026-12-06/REPORT.md) · [Read the winning manuscripts](evaluations/collection-selection-2026-12-06/published/WINNERS.md) · [Earlier test of draft generation](evaluations/independent-stories-2026-12-05/REPORT.md)

## Start a story

In this project's chat, start a message with `[WP]` and give the premise. It can span several paragraphs. The Writer receives the text after the tag, and the reply links to the finished story.

Attach images to the prompt or a follow-up message to add them to the story’s reference art. The originals are saved in `stories/<story-folder>/art/references/`.

The terminal accepts the same tagged message. With `--prompt`, the Writer reads the entire UTF-8 prompt file, including any headings or tags.

```powershell
py -3.13 -X utf8 writer/write.py '[WP] At closing time, someone comes to the lost-and-found to claim a Tuesday.'
py -3.13 -X utf8 writer/write.py --prompt path/to/prompt.md
```

The default run directory is `writer/runs/<prompt hash>/`. It holds `prompt.md`, the finished `story.md`, the drafts, and the reader ballots and observations. Submitting the same prompt text again resumes an interrupted run or replays a finished one from its saved readings. Pass `--out tmp/my-story` to choose a different run directory, or pass `-` as the message to read a tagged submission from standard input. The command requires Python 3.11 or later. Generation requires a signed-in Codex CLI.

For a new run, `work/generation/prompt-draft-1.json`, `prompt-draft-2.json` and `prompt-draft-3.json` hold the initial complete finalists in their `raw` fields. Later numbers are challengers. `readings/selection/selection.json` identifies the final winner and its manuscript digest. `readings/collection/decisions.json` records the previous favorite, any prompt failures, and the specific plot similarities considered. Older saved runs resume their recorded recipe. To try a previously used prompt with the new Writer, give it a fresh `--out` directory.

A fresh collection starts empty. Each successful selection adds the winning story, and each run saves the history it actually used for offline replay. Linked Git worktrees share the database at `<git-common-dir>/story-writer/winner-history.sqlite3`. Set `WRITER_HISTORY_DB` to a database path to keep a separate collection. Outside Git, the default is `writer/runs/.winner-history.sqlite3`.

The plain reader's anonymous ballots in both orders decide between eligible alternatives when the individual favorite is displaced. A separate seven-question reading measures tradeoffs in evaluations. The previous full Writer beat one plain draft 72–8 with the plain reader and 81–6 with the seven-question reader on 96 matched prompts. [Plain-reader command](../judge/README.md#comparing-writer-drafts) · [Historical single-draft benchmark](evaluations/baseline-2026-11-28/REPORT.md)

The single-draft benchmark archives its acquisition code. Offline replay checks the prose, ballots and decisions exactly. Confidence bounds can differ by up to 10⁻¹² across numerical libraries. [Acquisition source](evaluations/baseline-2026-11-28/acquisition-baseline_trial.py)

## Verify the Writer tuning test

The [evaluation](evaluations/writer-2026-11-27/REPORT.md) shows the paired outcomes of each change, read by the Judge and the plain reader. The [protocol](evaluations/writer-2026-11-27/PROTOCOL.md) records the choice of prompts, comparison rules and confirmation criterion. Each cohort's `stories.zip` contains the exact generated drafts by mode and prompt ID. Its comparison folders contain the blind story key, raw ballots in both orders, and `tuning.json` with one row per prompt.

```powershell
py -3.13 -X utf8 judge/evidence_inventory.py writer/evaluations/writer-2026-11-27/EVIDENCE.sha256
py -3.13 -X utf8 writer/study.py replay --split development
```

Use `replay --split confirmation` for a study that reached confirmation. Replay checks the archived drafts and request digests and regenerates the result rows from the ballots. It uses the same Python dependencies as the [Judge](../judge/README.md).

## Verify the full Writer stakes comparison

The [full Writer trial](evaluations/premise-stakes-full-2026-11-27/REPORT.md) compares both drafting briefs on 160 fresh prompts. Each arm selects its own drafts and applies causal repair. The [ballot table](evaluations/premise-stakes-full-2026-11-27/comparison/ballots.tsv) identifies both choices, their confidence and the raw ballot file for each presentation order.

```powershell
py -3.13 -X utf8 writer/stakes_audit.py verify
py -3.13 -X utf8 writer/stakes_trial.py replay
py -3.13 -X utf8 writer/stakes_audit.py count
```

Replay rebuilds the 320 final stories and reads the archived ballots offline. The last command independently counts the original pair choices and checks every drafting request against its assigned brief. With the five pinned source shards in `tmp/top1-source`, `writer/stakes_trial.py resample` also reproduces the prompt manifest.
