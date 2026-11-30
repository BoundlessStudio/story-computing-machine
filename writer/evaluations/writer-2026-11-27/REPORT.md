# Tuning the Writer

**Causal repair is the active Writer revision.** On 80 confirmation prompts, the plain reader preferred causal repair 21 times and the current recipe 10 times. The Judge preferred the change 26 times and the current recipe 8 times. [Active recipe](release.json) · [Protocol](PROTOCOL.md)

The incumbent follows the documented `wants-1` recipe. It creates three candidates, uses two plain readings of each initial pair, writes a fourth or fifth if the choice is unsettled, and repairs passages flagged by two first-read observers and two factual checkers. Causal repair replaces the last step with permission to repair the underlying scene. The payoff pass starts from the incumbent output and revisits the setup and ending.

The historical Opus runs are absent from this workspace, and the local account returned its weekly limit. The benchmark reconstructs the incumbent with GPT-6.2 Sol at high effort and uses that model for every writing arm. Both reading arms use the frozen Astra release. Every variant sees the same prompt and shares the original drafting and selection. The writer received the prompt and the inputs appropriate to its stage. [Pinned run settings](settings.json)

## Head-to-head preferences

Each cell gives **change wins – incumbent wins – unresolved**. A preference requires the same choice in both presentation orders. Identical drafts and order disagreements count as unresolved. Net preference is the difference in win shares over all prompts, with a simultaneous exact 95% interval in parentheses.

| Cohort | Change | Plain reader | Plain net preference | Judge | Judge net preference | Both readers agree | Qualified Judge | Identical drafts |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Development | Causal repair | 20–8–52 | +15.0 pp (-5.2 to +33.6) | 23–7–50 | +20.0 pp (-0.5 to +38.4) | 19–5–56 | 0–0–80 | 43 |
| Development | Payoff pass | 6–1–73 | +6.2 pp (-5.3 to +16.9) | 6–1–73 | +6.2 pp (-5.3 to +16.9) | 6–1–73 | 0–0–80 | 72 |
| Confirmation | Causal repair | 21–10–49 | +13.8 pp (-7.2 to +33.3) | 26–8–46 | +22.5 pp (+1.1 to +41.6) | 19–8–53 | 0–0–80 | 40 |

The development plain selector settled 45 prompts after the first three drafts and 76 within five. The cold readers and consistency checkers flagged 42 selected drafts. The two repair methods worked from those same observations. The payoff instruction left 72 exact copies of the incumbent output.

Development, causal repair. Counting two agreeing fairly or sure ballots, the plain reader gave the change 15 wins and the incumbent 2. The seven-question reader also applied its follow check and gave it 13 wins and the incumbent 1.

Development, payoff pass. Counting two agreeing fairly or sure ballots, the plain reader gave the change 6 wins and the incumbent 1. The seven-question reader also applied its follow check and gave it 6 wins and the incumbent 0.

Confirmation, causal repair. Counting two agreeing fairly or sure ballots, the plain reader gave the change 10 wins and the incumbent 4. The seven-question reader also applied its follow check and gave it 14 wins and the incumbent 3.


## What the readers noticed

The seven-question Judge marked each trait head-to-head in both orders. Each cell gives the change wins and incumbent wins when the two readings agreed on that trait. Every other prompt was unresolved for that trait.

| Cohort and change | Follow | Heart | Humor | Dialogue | Stakes | Payoff | Delivers prompt |
|---|---:|---:|---:|---:|---:|---:|---:|
| Development, causal repair | 22–9 | 3–1 | 1–0 | 11–1 | 0–1 | 10–1 | 4–0 |
| Development, payoff pass | 3–0 | 6–2 | 0–0 | 2–0 | 0–0 | 6–1 | 0–0 |
| Confirmation, causal repair | 28–5 | 2–4 | 2–0 | 8–6 | 2–0 | 8–2 | 4–0 |

In confirmation prompt `s4-002726`, a classroom door is still a portal after it moves to the playground. The revision explains the rescue in order. The soldiers cut the door free, carried it outside, and opened it far enough to attach a rescue strap. Both readers chose the revision in both orders, and the seven-question ballots marked it easier to follow. The story archive identifies the two versions by that prompt ID. [Complete drafts](confirmation/stories.zip) · [Per-prompt choices](confirmation/causal-repair/tuning.json)


## Release decision

Causal repair qualified on development and was fixed before the comparison on the reserve sample. Its one-sided exact sign-test p was 0.0354. The release required p below 0.05 from the plain reader and a positive net preference from the Judge. The sign test uses the decisive preferences. The intervals above describe the change over all prompts. The evidence supported adopting the change. [Development freeze](development/decision.json) · [Confirmation results](confirmation/causal-repair/tuning.json)

## Grounding stakes in the premise

The development archive revealed repeated material across unrelated prompts. Of the 240 initial drafts, 209 contained “water” and 88 contained a word beginning with “flood.” Neither appeared in those 80 prompts. A supplementary test rewrote just the sentence in the brief about danger and stakes, then compared the new first draft with the incumbent first draft on the same prompts.

| Matched first drafts | Plain change–incumbent–unresolved | Judge change–incumbent–unresolved | Water, incumbent to change | River, incumbent to change | Flood, incumbent to change |
|---|---:|---:|---:|---:|---:|
| Development, 40 prompts | 19–11–10 | 18–12–10 | 34 → 25 | 24 → 12 | 13 → 6 |
| Confirmation, 40 prompts | 24–10–6 | 16–14–10 | 36 → 27 | 27 → 17 | 18 → 9 |

Across the 80 matched first drafts, the premise-specific brief won 43–21 with the plain reader and 34–26 with the Judge. Flood-related terms appeared in 15 drafts under the new brief and 31 under the incumbent. The new brief scored a positive net preference with both readers in each cohort.


Each term count is the number of stories containing that term. It can include incidental details. The comparison measures the first-draft brief. [Drafting protocol](drafting/PROTOCOL.md) · [Development first drafts and ballots](drafting/development) · [Confirmation first drafts and ballots](drafting/confirmation)


These outcomes measure the two model readers on this set of generated stories. The active Judge continues to provide advisory recommendations for individual drafts. [Earlier human validation](../../../judge/evaluations/ranker-2026-11-27/REPORT.md)

## Stories and ballots

The final text archives contain the complete drafts keyed by prompt ID. The response archives hold the original Writer generation and revision records. The production folders retain the draft-selection ballots and the notes used by the editor. Each comparison has a blind draft key, raw field ballots and raw pair ballots from both reader arms.

- [Development stories](development/stories.zip) · [Original Writer responses](development/writer-responses.zip) · [Causal repair ballots](development/causal-repair/incumbent/pair/pair-ballots) · [Payoff ballots](development/payoff/incumbent/pair/pair-ballots)
- [Confirmation stories](confirmation/stories.zip) · [Original Writer responses](confirmation/writer-responses.zip) · [Confirmation ballots](confirmation/causal-repair/incumbent/pair/pair-ballots)

Run these commands from the repository root to verify the saved evidence and rebuild the choices from the original requests, prose and ballots.

```powershell
py -3.13 -X utf8 writer/study.py verify
py -3.13 -X utf8 writer/study.py replay --split development
py -3.13 -X utf8 writer/study.py replay --split confirmation
py -3.13 -X utf8 writer/drafting_study.py replay --split development
py -3.13 -X utf8 writer/drafting_study.py replay --split confirmation
```

[Evidence checksums](EVIDENCE.sha256) · [Writer command](../../README.md)
