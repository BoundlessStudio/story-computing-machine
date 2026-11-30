# The Writer

The Writer asks for consequences that grow out of the prompt and the characters’ choices. It uses that brief for each of its three to five drafts, lets the plain reader select a story, and applies causal repair when a cold reader loses the thread or a checker finds a contradiction. [Active release and paired results](evaluations/premise-stakes-full-2026-11-27/REPORT.md)

## Start a story

In this project's chat, start a message with `[WP]` and give the premise. It can span several paragraphs. The Writer receives the text after the tag, and the reply links to the finished story.

Attach images to the prompt or a follow-up message to add them to the story’s reference art. The originals are saved in `stories/<story-folder>/art/references/`.

The terminal accepts the same tagged message. With `--prompt`, the Writer reads the entire UTF-8 prompt file, including any headings or tags.

```powershell
py -3.13 -X utf8 writer/write.py '[WP] At closing time, someone comes to the lost-and-found to claim a Tuesday.'
py -3.13 -X utf8 writer/write.py --prompt path/to/prompt.md
```

The default run directory is `writer/runs/<prompt hash>/`. It holds `prompt.md`, the finished `story.md`, the drafts, and the reader ballots and observations. Submitting the same prompt text again resumes an interrupted run or replays a finished one from its saved readings. Pass `--out tmp/my-story` to choose a different run directory, or pass `-` as the message to read a tagged submission from standard input. The command requires Python 3.11 or later. Generation requires a signed-in Codex CLI.

The plain reader decides between drafts. A second paired reading records the seven questions for analysis. On 96 matched prompts, the full Writer beat one plain draft 72–8 with the plain reader and 81–6 with the seven-question reader. [Plain-reader command](../judge/README.md#comparing-writer-drafts) · [Single-draft benchmark and ballots](evaluations/baseline-2026-11-28/REPORT.md)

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
