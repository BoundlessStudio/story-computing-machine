# Picking the first-place story

27 November 2026

**The seven-question Judge and the plain reader each picked the Reddit winner on 26 of 80 prompts (32.5%).** They got 21 prompts right together. The five wins unique to each reader exactly offset one another. The seven questions supplied diagnostics but showed no first-place accuracy gain on this sample. [Per-prompt picks](results.json)

| Result | Seven-question Judge | Plain reader |
|---|---:|---:|
| First-place picks | 26/80 (32.5%) | 26/80 (32.5%) |
| 95% Wilson interval | 23.2–43.4% | 23.2–43.4% |
| Prompts with a confirmed pick | 17/80 (21.3%) | 33/80 (41.3%) |
| Correct among confirmed picks | 6/17 (35.3%) | 13/33 (39.4%) |
| Confirmed picks that missed first place | 11 | 20 |
| Prompts left unsettled | 63 | 47 |
| Matches with the same choice in both orders | 546/631 (86.5%) | 529/631 (83.8%) |

Both readers missed first place on 49 prompts. They selected the same story on 65 of 80, including 44 where that story finished below first. The two-sided exact paired McNemar test gives *p* = 1.00 from the ten discordant outcomes. Picking uniformly from each field would average **17.8%** across these prompts. This experiment measures retrieval of the observed Reddit vote winner under one seeded bracket per prompt. Votes can reflect when a reply was posted as well as how people responded to the writing. [Protocol](PROTOCOL.md) · [Field manifest](manifest.json)

| Qualifying stories per prompt | Prompts | Judge correct | Plain correct |
|---|---:|---:|---:|
| 3–4 | 30 | 11 | 9 |
| 5–8 | 22 | 9 | 11 |
| 9–16 | 18 | 4 | 4 |
| 17–52 | 10 | 2 | 2 |

## What the readers saw

Both readers ran Claude Opus 5.5 at low effort with tools disabled. Each received the same public prompt and two complete, cleaned stories. The Judge filled in seven comparative answers and chose a story. The plain reader went straight to the choice. Fresh sessions returned only ballot lines. The six source posts with a usable, nonempty body were checked before reading. The protocol excluded marked edits on three posts. One such edit, on `s2-045775`, added setting guidance after publication. Both readers received the original version of that prompt. No votes, ranks, timestamps, source IDs, author names from metadata or tournament positions were supplied. [Exact instructions and settings](reader-settings.json) · [One saved request and response record](ballots/round-1/batch-001.json)

The sample contains 711 qualifying stories across 80 previously unused prompt titles from shard 2. It excludes titles found anywhere in raw shards 0 or 1. Every qualifying story on each sampled prompt entered the bracket, including close runners-up and stories posted later. The largest field had 52 stories. The seed and a newline followed by the source prompt ID produce the SHA-256 sampling key. Separate hash inputs assign the anonymous IDs, bracket positions and primary display orders. [Sample builder](../../top1_sample.py) · [Pinned source files](https://huggingface.co/datasets/euclaise/WritingPrompts_preferences/tree/44c826904b0852a6e3bc6b06c294122d230e92ff/default/train)

Both arms started from the same balanced bracket. The primary ballot advanced its choice even on a coin toss. A separate reading reversed the stories. To confirm a champion, every match that champion won had to agree in both orders, with at least `fairly` confidence each time. The Judge also had to find its choice at least as easy to follow each time. Both readers completed 631 matches, or 2,524 individual ballots across 284 fresh requests. Every request passed validation on its first attempt. [Raw ballots](ballots/) · [Scoring and replay code](../../top1.py)

## Jamie’s blind choice

Two fresh drafts answered the first sampled prompt, about discovering a language in the white noise from machines. Two isolated writing sessions received the same prompt and saw none of the Reddit replies. Both readers submitted their predictions in both orders before Jamie saw the packet. Jamie replied, **“I like both these stories but A better.”** Both readers picked B when presented with A first, and A when presented with B first. Both primary predictions missed. Both selectors abstained. This is one directly observed preference between two drafts Jamie liked. [Reading packet](personal/READ.md) · [Human ballot and prediction hashes](personal/human-ballot.json) · [Personal results](personal/results.json)

## Earlier judgments Claude overlooked

| Story | What Jamie recorded | What could be tested |
|---|---|---|
| *A New Body* | Rejected *All My Hands* and wanted a new direction. Liked the *Grand Theft Me* heist premise if it was set up carefully, and wanted Fara’s reckless, costly choice retained. | The exact rejected draft and the remake survive. Both readers switched their choice when the order reversed. Jamie’s comments on the remake concern particular decisions. A whole-story preference between the two remains unknown. |
| *The Weight of Falling Up* | Disliked the earlier final, then liked the later ending with a reservation about levitation resembling the protagonist’s idea. Afterwards requested wind-powered shoe runes. | The July production record preserves all three directions. Its earlier draft has the levitation peer and its surviving final incorporates the later wind-rune change. The exact two finals associated with the negative and positive comments could not be verified, so this comparison has no scored ballot. |
| *What the Town Owed Her* | Asked to restore the original and repair its dialogue. Found the later pipeline final confusing and hard to follow. | Both readers chose the rejected final over the original in both orders. The Judge also called that final harder to follow twice, so its repaired selector abstained. The plain selector confirmed it. |

The feedback record also includes Jamie’s direct comments on diminished stakes in *The Last Thing Heaven Saw*, the direction of *The House Beneath the Horns*, the technician’s role in *Gallery of Hours*, and dialogue across the three *Daughter of the Sun* drafts. Each observation retains its scope and source. The two retrospective comparisons have their own archived ballots. Eight preliminary historical readings containing editorial front matter were superseded by clean readings. The fresh personal pair and the Reddit experiment were unaffected. [Feedback and source revisions](personal/feedback.json) · [Exact historical input hashes](personal/historical-sources.json) · [Personal ballots](personal/predictions/) · [Superseded historical records](personal/superseded-with-editorial-metadata/)

## Verification

From the repository root, Python 3.11 or later can check the 288 archived evidence files and replay every bracket directly from the saved ballot text. The second command verifies the personal packet, source revisions, prediction timestamps, hashes and verdicts. Both run offline.

```powershell
python judge/top1.py score
python judge/top1_personal.py
```

To reproduce the sample and verify every exact model input, use a Python installation with PyArrow. The first command fetches missing source shards at their pinned revision and validates their SHA-256 digests. It reconstructs the field roster, source offsets, ranks and cleaned texts. The second verifies all 284 input hashes during replay. The regression suite exercises the scoring and selection repairs with known answers.

```powershell
py -3.13 judge/top1_sample.py --fetch
python judge/top1.py score --source tmp/top1-source/payloads.json
python -m unittest discover -s judge -p "test_*.py"
```

A second implementation independently checked the sampled titles, all 711 candidate texts and vote ranks against the Parquet data, then reconstructed all 160 champions and their confirmation flags from the raw ballots. The SHA-256 of the LF-normalized evidence list is `1d7253f2731d4c3fcb2250c0e0271b2881cb232c1bda7eb21bac8edd7a3198bc`. [Evidence checksums](EVIDENCE.sha256)
