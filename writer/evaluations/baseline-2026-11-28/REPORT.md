# The full Writer against one draft

**The current Writer beat a single plain draft 72–8 with the plain reader and 81–6 with the seven-question reader.** Both arms used the released GPT-6.2 Sol model and effort on the same 96 previously unused prompt IDs. The result met the predeclared rule. [Protocol](PROTOCOL.md) · [Decision](decision.json)

## Preferences for the full Writer

Each cell gives full Writer wins, control wins and unresolved prompts. The two orders had to give the same choice to award a win. Identical stories and order disagreements count toward the total of 96 prompts.

| Control | Plain reader | Seven-question reader | Both readers agreed | Plain net preference and 95% interval | Plain one-sided sign-test p |
|---|---:|---:|---:|---:|---:|
| Single plain draft | 72–8–16 | 81–6–9 | 72–5–19 | +66.7 pp (+46.8 to +81.1) | 2.69 × 10⁻¹⁴ |
| Single draft with the full brief | 58–15–23 | 62–18–16 | 54–11–31 | +44.8 pp (+22.7 to +63.2) | 2.05 × 10⁻⁷ |
| Minimal repair of the same selected draft | 26–4–66 | 27–6–63 | 25–3–68 | +22.9 pp (+6.2 to +37.6) | 2.97 × 10⁻⁵ |

The plain control received the shared opening instruction and the writing prompt. The second control also received the full premise-specific brief. Each control generated one independent draft. The full Writer generated and selected among drafts and applied causal repair. The same-brief comparison supports those stages as a bundle. [Plain control results](comparison/single-plain/result.json) · [Same-brief results](comparison/single-brief/result.json)

The repair comparison isolates the edit. Both editors worked from the same draft and observations. Fifty-seven of the 96 story pairs were identical. Among the remaining 39, the plain reader chose causal repair 26 times and minimal repair 4 times, with 9 unresolved. The seven-question reader found the causal version easier to follow 26 times and the minimal version easier 5 times. The earlier matched study gave the plain reader 21–10 on the previous brief. [Matched repair results](comparison/minimal-repair/result.json) · [Earlier repair test](../writer-2026-11-27/REPORT.md)

## What changed for the reader

| Question | Full Writer vs plain single draft | Full Writer vs same-brief single draft | Causal vs minimal repair |
|---|---:|---:|---:|
| Easier to follow | 38–36–22 | 48–25–23 | 26–5–65 |
| More heart | 63–20–13 | 48–27–21 | 5–1–90 |
| More humor | 90–2–4 | 40–35–21 | 3–0–93 |
| Clearer dialogue | 71–3–22 | 51–24–21 | 13–2–81 |
| Bigger stakes | 75–15–6 | 42–38–16 | 2–0–94 |
| Better payoff | 71–12–13 | 61–21–14 | 10–1–85 |
| Delivered more of the prompt | 65–12–19 | 56–21–19 | 3–0–93 |

Followability was close against the single plain draft at 38–36. The full Writer led on that trait against the same-brief control and the minimal repair. The full Writer also produced bigger stories than the plain draft on 75 prompts. The older danger brief had a larger scale than the current brief in the earlier comparison, where it won the same question 151–4. [Stakes trial](../premise-stakes-full-2026-11-27/REPORT.md)

In the four earlier examples, both stories about colliding superpowers had physical danger. The bubble story gives the father a clear part in ending it, because his laugh is the one thing that bursts the bubble. In the other pair, the harbor gate makes the missing emotion matter to a whole town. The character spends years of unexpressed love and loses the hand he writes with. The cistern story gives the same premise an immediate family consequence. These pairs illustrate the scale the earlier brief could give a prompt while still earning it from the premise. [Four complete examples](../premise-stakes-full-2026-11-27/examples.md)

## Evidence and replay

The prompts came from an already opened WritingPrompts shard, with distinct IDs and text from prior Writer trials and the historical sealed split excluded. The same two model readers, both set to GPT-6.2 Astra at low effort, saw the finished stories anonymously in both orders. The benchmark measures preferences under these readers. Personal ballots and public human votes provide their own evidence. [Prompt source and freeze](freeze.json) · [Human-vote test](../../../judge/evaluations/generated-fiction-2026-11-28/REPORT.md)

Offline replay reconstructed the 384 final stories from saved requests, selection ballots, observations and edits. The independent tally matched 924 original pair ballots to their story labels and presentation orders. The evidence contains 1,106 distinct accepted sessions across drafting, selection, observation, repair and final evaluation. [Independent check](independent-check.json) · [Checksums](EVIDENCE.sha256)

- [Ballot table with both orders](comparison/ballots.tsv) · [Raw baseline ballots](comparison/single-plain/pair-ballots) · [Same-brief ballots](comparison/single-brief/pair-ballots) · [Repair ballots](comparison/minimal-repair/pair-ballots)
- [All finished stories](stories.zip) · [Writer response archives](responses) · [Draft selection and observations](production)

```powershell
py -3.13 -X utf8 writer/baseline_trial.py verify
py -3.13 -X utf8 writer/baseline_trial.py replay
```
