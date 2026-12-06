# What changed when the Writer chose its winners together

On the same 20 prompts and the same 66 complete finalists, the new selector changed ten winners. Two blind readings of each collection identified **seven of the same repeated plot pairs under the previous selector and two under the new one**. Both readings comparing the books preferred the new collection. Read on their own, six of the displaced stories were preferred to their replacements. [Read the twenty matched winners](published/WINNERS.md) · [Story-by-story notes and both book ballots](published/READINGS.md)

## What happened to the rescues

**The fisherman and the Mars landing.** The old winners both sent an explorer’s daughter inside something mistaken for terrain. Her parent could perceive an escape route she could not see and talked her out from a distance. The Mars story still uses that turn. In the new fisherman story, landing a bluefin makes its younger selves disappear. Ed and Mae let a valuable second fish go while their boat is up for sale. The ending turns on who hires whom when they next fish together. The father’s ability to sense fish drives both the mystery and the choice. [Fisherman](published/WINNERS.md#s0-006806) · [Mars landing](published/WINNERS.md#s0-015475)

**The superhero parenting post and the veteran on the train.** The old parenting post emptied a sinking ferry through a child’s coat closet. The old veteran story freed a passenger from a train carriage tipping into a river. The new parent has already used the bath mat to catch his son out. When a gym beam warns the child it is splitting, the father has a real question for the forum about when a child may interrogate an object. The new veteran still rides a train diverted by flooding. Her survival now depends on trusting her daughter with the replacement for her military heart controller. The story gives up a memorable moment from the old winner, when Len sees Mara’s smile lock as she returns for him and understands what turning back cost her. [Parenting post](published/WINNERS.md#s0-000685) · [Veteran](published/WINNERS.md#one-purple-shoe)

**The time-loop dog.** The old dog brought a day back for centuries because his owner once asked him to. Taken alone, that makes an affecting farewell. Read after Maisie's dead rabbit and the diner's final appointment, it was another chance to give a loved one permission to leave. The new dog has spent those years befriending a trapped meter reader. When the rescue goes wrong, Sal points out that they still have four minutes together. Both whole-book ballots singled out this change. [Dog](published/WINNERS.md#s0-046625) · [Reader responses](published/READINGS.md)

## What still repeats

Both readings independently linked the bakery guardian and the mill blackout. A neighborhood effort stalls at an old machine. A worker who knows the room puts it right with one practiced movement, kicking the bakery shaft or turning the mill adjustment wheel. Both readings also linked the empress’s orange and the witch’s year. A magical pull starts tearing the world around it apart, and someone breaks the connection at a personal cost. Those were the two surviving pairs. [Guardians](published/WINNERS.md#knock-it-home) · [Blackout](published/WINNERS.md#s0-023307) · [Orange](published/WINNERS.md#orange-socks) · [Witch](published/WINNERS.md#s0-006945)

Counting pairs understates how recognizable the voice remains. The parenting post, the dragon’s marginal corrections and Medusa’s date all spend substantial time handling emergencies. Wry dialogue under pressure, several people lifting or fixing something together, and an ordinary object returning for a tender last beat recur. The talking tattoo still gets the floodgate story. Neither reading flagged a material prompt departure, but a premise can be honored and still give way to a familiar middle. [Full group reading](published/READINGS.md) · [Living Ink](published/WINNERS.md#living-ink)

## The matched comparison

| Selection rule | Winners changed | Repeated pairs, forward / reverse | Same pairs in both | Broader shared setups in both | Old winner preferred alone | Book preferences vs. previous |
|---|---:|---:|---:|---:|---:|---:|
| Previous release | 0 | 12 / 10 | 7 | 18 | — | — |
| Prefer least overlap, 16 starter stories | 14 | 7 / 7 | 4 | 13 | 13 | 2 of 2 new |
| **Prefer least overlap, start empty (released)** | **10** | **4 / 6** | **2** | **6** | **6** | **2 of 2 new** |
| Require a larger improvement, 16 starter stories | 8 | 6 / 10 | 6 | 15 | 5 | 2 of 2 new |
| Require a larger improvement, start empty | 4 | 8 / 12 | 5 | 17 | 4 | 2 of 2 new |

Each book contains fourteen public study prompts and six of Jamie’s own prompts. Each pair count refers to two stories written for different prompts. The same underlying plot had to be identified in both presentation orders to enter the primary count. The previous study found eight such pairs in the same unchanged control collection. The fresh reading found seven. The individual ballots and the two tallies for each book show the sensitivity to presentation and reader judgment. These are model readings on a development cohort used in the earlier Writer study. Jamie’s preferences and performance on fresh prompts remain unmeasured. [Original protocol](PROTOCOL.md) · [Previous group reading](../independent-stories-2026-12-05/READINGS.md)

**Individual reading has a real cost.** Of the ten changed stories, the plain reader favored the previous winner in six, split in four and agreed on none for the replacement. On Jamie’s six prompts, two stayed the same, two favored the old winner, and two split. The seven-question reader preferred two new winners overall, six previous winners, and split on two. Its prompt-fit question favored the previous winner six times and the new one once among the substitutions. Against the independent single-draft control, the plain reader preferred the released selections 10–6 with four splits, and the seven-question reader favored them 11–4 with five splits. [All counts by reader, trait and prompt group](comparison.json)

The narrower rules displaced fewer individual favorites. Both direct book readings even preferred the narrower rule when comparing like starting histories. In a direct comparison with the released book, the narrower seeded book also won both preferences. Its readers especially missed the gannets flying beneath the raised Atlantic and the veteran’s involuntary smile. Those rules still left five or six repeated plot pairs. Their threshold, set before running them, was to at least halve the previous seven. The selected rule cleared it with two and incurred six individual losses compared with thirteen when it used starter stories. Both direct readings comparing the two starting histories for that rule split one each way. [Narrower-rule criteria](FOLLOWUP.md) · [Starting-history criteria](HISTORY.md) · [Full ballots](followups.zip)

## How the active selector works

The previous Writer supplies the whole roster, including its exact finished favorite. A reader describes what each prompt gives, what its finalist invents, how the action resolves, and any material failure. Another reader compares those accounts against the most recent twenty winners for distinct other prompts. A close match in predicament and resolution costs three points. A concrete resemblance across several beats costs one. Similarities required by the prompt are excluded. The selector prioritizes manuscripts without a material failure, then the lowest overlap. It keeps the old favorite on a tie and otherwise uses the anonymous plain-reader ballots among eligible alternatives. Each accepted winner becomes history for the next choice. [Selector](../../collection_selector.py) · [Winner history](../../winner_history.py)

Only the choice among existing texts varied in this test. All four variants saw prompts in the same order and could use only earlier selections. Evaluators read the full anonymous manuscripts, including the originals for the controls. Raw ballots, selected text, reading order and comparison keys are saved. Offline replay reconstructs all four collection histories, the matched outcomes and the published reading copies. [Initial readings](readings.zip) · [Follow-up readings](followups.zip) · [Release decision](decision.json)

```powershell
py -3.13 -X utf8 writer/evaluations/collection-selection-2026-12-06/final_comparison.py replay
```
