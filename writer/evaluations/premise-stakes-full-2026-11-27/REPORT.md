# Premise-specific stakes in the full Writer

**The Writer now uses the premise-specific brief for every draft and applies causal repair to the selected story.** On 160 fresh prompts, the plain reader preferred the new Writer 101 times and the previous Writer 23 times. The Judge preferred the new Writer 84 times and the previous Writer 42 times. Both readers used GPT-6.2 Astra with different instructions. These results measure their preferences for the finished stories. [Release decision](release.json) · [Frozen protocol](PROTOCOL.md)

## Finished-story preferences

Each reader saw each pair anonymously in both orders. A win required the same pick in both orders. All 160 pairs contained different stories, so every unresolved result for an individual reader came from a change of pick on reversal. Net preference is the difference between the two win counts divided by all 160 prompts.

| Reader | New brief | Previous brief | Unresolved | Net preference for new brief, with 95% interval |
|---|---:|---:|---:|---:|
| Plain reader | 101 | 23 | 36 | +48.8 percentage points (+32.3 to +62.8) |
| Judge | 84 | 42 | 34 | +26.3 percentage points (+8.5 to +42.7) |
| Both readers agreed | 78 | 21 | 61 | +35.6 percentage points (+19.4 to +50.1) |

Before generating any drafts, we fixed the adoption rule. The plain reader had to favor the new brief with a one-sided exact sign-test p below 0.05, and the Judge had to record more wins than losses for it. The plain-reader p was 3.74 × 10⁻¹³ across 124 decisive prompts. The Judge’s p was 0.000115 across 126 decisive prompts. The intervals in the table use simultaneous exact bounds on win and loss shares over all prompts. [Frozen settings and briefs](freeze.json) · [Per-prompt scores](comparison/tuning.json)

Both readers chose opposite winners on eight prompts. On another 53, at least one reader changed its pick on reversal. Requiring both readings to be at least fairly confident gave the new brief a 100–23 advantage with the plain reader and a 56–11 advantage with the Judge, whose confidence rule also checks followability. The Judge’s separate calibrated recommendation for an individual draft favored the new brief once and abstained on 159 prompts. [Original pair ballots](comparison/incumbent/pair/pair-ballots) · [Judge recommendations](comparison/judgments.json)

## What the stories gained and lost

The Judge most consistently favored the new brief for dialogue, ease of following the story, and delivering on the prompt. **The Judge gave the previous brief bigger stakes on 151 prompts.** On those same 151, its overall choices were 80 for the new Writer, 42 for the previous Writer and 29 unresolved. Its bigger-stakes question asks about danger, wonder, and what events cost the characters. [Judge questions](../../../judge/judge-8.md) · [Trait ballots and totals](comparison/tuning.json)

| Judge question | New brief | Previous brief | Unresolved |
|---|---:|---:|---:|
| Easier to follow | 106 | 24 | 30 |
| More heart | 71 | 61 | 28 |
| More humor | 93 | 41 | 26 |
| Clearer dialogue | 114 | 20 | 26 |
| Bigger stakes | 4 | 151 | 5 |
| Better payoff | 76 | 56 | 28 |
| Delivered more of the prompt | 96 | 28 | 36 |

In a prompt about two seemingly useless superpowers, a woman can make bubbles grow until they burst. She touches a bubble that can burst only when its maker laughs. He is carrying his father’s ashes. Both readers chose this story, where the rules of the two powers make a grieving man’s laughter matter to everyone in the station. Both preferred the previous Writer on a different prompt about emotions that build up as powers. There, a character spends a lifetime of unexpressed love to seal a harbor gate, and his sister’s repair report records the cost as one right hand. These are the first cases in manifest order with agreement in each direction. [Read all four finished stories](examples.md)

Flood-related words appeared in 58 previous-brief stories and 25 new-brief stories. “River” fell from 81 to 48 and “water” from 136 to 98. One prompt contained “water”. None contained the other terms. Each count includes any occurrence within a story, including incidental details. [Term counts](terms.json)

## Run and verification

The cohort came from the final shard of the pinned public WritingPrompts dataset, using posts with at least 100 votes. Checks found zero overlap with earlier Writer prompt IDs, earlier-shard normalized titles or sealed titles. Both Writers used GPT-6.2 Sol at high effort. Each generated three initial drafts and up to two challengers, ran its own plain-reader selection, collected two cold reads and two consistency checks, and applied causal repair where those reads found a problem. [Prompt manifest](prompts.json) · [Previous Writer release](../writer-2026-11-27/release.json)

The previous Writer generated 592 drafts, and the new Writer generated 574. Every drafting request, including all 94 new-brief challengers, matched its assigned brief. Offline replay reproduced all 320 finished stories. An independent count matched all 640 final pair ballots to the archived stories and the presentation order. The archive also contains 640 individual story ratings. Across drafting, selection, repair and final evaluation, all 2,484 accepted requests had distinct session IDs and zero recorded tool events. The collector reran 271 requests that invoked a tool. Every sampled prompt contributed to the result. [Independent verification](verification.json) · [Checksums](EVIDENCE.sha256)

- [Ballot table with both orders and confidence](comparison/ballots.tsv) · [Raw final ballots](comparison/incumbent/pair/pair-ballots) · [Blind story key](comparison/draft-key.json) · [Individual story ratings](comparison/field-ballots)
- [All 320 finished stories](stories.zip) · [Previous Writer responses](current/writer-responses.zip) · [New Writer responses](premise-stakes/writer-responses.zip)
- [Previous Writer selection ballots and observations](current/production) · [New Writer selection ballots and observations](premise-stakes/production) · [Replay commands](../../README.md#verify-the-full-writer-stakes-comparison)
