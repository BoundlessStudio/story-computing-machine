# Human votes on model-written fiction

The seven-question reader matched **48 of 74** decisive human votes. The plain reader matched **45 of 74**. The paired difference was **+4.1 percentage points** with a 95% paired bootstrap interval of **−4.1 to +12.2 points** and exact McNemar p of **0.508**. The plain reader remains the Writer’s selection instrument. The seven questions document why the drafts read differently. [Frozen protocol](PROTOCOL.md) · [Results by reader and shard](results.json)

| Reader | First order, correct | Reverse order, correct | Correct when both orders agreed | Correct on qualified decisive pairs |
|---|---:|---:|---:|---:|
| Plain reader | 45/74 | 43/74 | 41/68 | 38/60 |
| Seven-question reader | 48/74 | 46/74 | 42/64 | 24/40 |
| Reddit lexical model | 37/74 | 37/74 | 37/74 | — |

Both reader prompts used GPT-6.2 Astra at low effort. The seven-question reader got six decisive votes right that the plain reader missed. The plain reader uniquely got three right. The test also included 17 human ties or both-bad votes. The plain reader abstained on one and the seven-question reader abstained on seven. A qualified choice requires the same choice in both orders and sufficient confidence. The seven-question qualification also checks first-read clarity. The text model produced one order-independent ranking per pair for the research comparison. [Per-pair predictions](predictions.json) · [Original ballots](ballots/pair-ballots)

The earlier human-fiction tests gave the plain reader 101 of 157, the seven-question reader 99, and the lexical model 80. On the new test the lexical model matched half of the decisive votes. Its earlier Reddit results describe a different population. In both stages, the plain reader and seven-question reader gave similar overall results on human preferences. [Earlier aggregated results](../ranker-2026-11-27/arena-pooled/metrics.json)

## What was held out

The test used all 91 eligible distinct pairs after applying the frozen English fiction filters and excluding earlier eligible prompts, sessions and response text. Shard 4 supplied 42 pairs, and shard 5 supplied 49. Source files, eligibility, reader settings and the research version were frozen before the two source files were fetched. Arena shard 6 remains reserved. The manifest stores original outcome labels, IDs and content hashes. Text stays in the ignored source cache. [Pinned Arena source](https://huggingface.co/datasets/lmarena-ai/arena-human-preference-140k/tree/6322995ab34d7c2693e3f47dd13fa5caa0789a74/data) · [Manifest](manifest.json) · [Freeze](freeze.json)

The 171 of 480 result in the earlier Reddit study describes the bracket chosen after reading those two comparisons. The registered Arena test measures how the previously specified readers predict preferences among model-written stories. Jamie’s anonymous votes are the direct measure of Jamie’s taste. [Reddit evaluation](../ranker-2026-11-27/REPORT.md) · [Past personal ballots](../ranker-2026-11-27/personal/ballot-evidence.json)

```powershell
py -3.13 -X utf8 judge/generated_fiction_test.py verify
py -3.13 -X utf8 judge/generated_fiction_test.py replay
py -3.13 -X utf8 judge/generated_fiction_test.py replay --source
```

Replay recounts both orders and reconstructs the lexical rankings from saved signals. With the pinned sources, the last command rebuilds the sample and verifies the reader request hashes against the prose. [Checksums](EVIDENCE.sha256)
