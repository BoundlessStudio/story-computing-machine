# The Writer

The Writer asks for consequences that grow out of the prompt and the characters’ choices. It uses that brief for each of its three to five drafts, lets the plain reader select a story, and applies causal repair when a cold reader loses the thread or a checker finds a contradiction. [Active release and paired results](evaluations/premise-stakes-full-2026-11-27/REPORT.md)

```powershell
py -3.13 -X utf8 writer/write.py --prompt path/to/prompt.md --out tmp/my-story
```

The command writes `story.md` plus the selection ballots and reader observations. Re-running with the same prompt and output path resumes from the saved requests. It uses the model and effort in the tested recipe and a signed-in Codex CLI.

## Verify the Writer tuning test

The [evaluation](evaluations/writer-2026-11-27/REPORT.md) shows the paired outcomes of each change, read by the Judge and the plain reader. The [protocol](evaluations/writer-2026-11-27/PROTOCOL.md) records the choice of prompts, comparison rules and confirmation criterion. Each cohort's `stories.zip` contains the exact generated drafts by mode and prompt ID. Its comparison folders contain the blind story key, raw ballots in both orders, and `tuning.json` with one row per prompt.

```powershell
py -3.13 -X utf8 writer/study.py verify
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
