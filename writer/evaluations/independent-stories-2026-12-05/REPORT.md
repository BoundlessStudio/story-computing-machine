# Different drafts from the same prompt

**Adopted in this checkout.** On twenty matched prompts, the previous Writer offered sixteen pairs of initial drafts with substantially the same invented conflict and decisive action. The new Writer offered zero. The improvement was smaller in the finished collection. Both readings still identified eight recurring plot pairs in common with one another, exactly as many as for the previous Writer. [Complete group reading](READINGS.md) · [Matched manuscripts](WINNERS.md)

## What changed

The previous Writer's complete selected story provides the first finalist. A reader describes what that story invented beyond the prompt. A second writer gets that description and the full original prompt, and discovers its own plot, scenes and ending. A third writer gets brief descriptions of the first two manuscripts. Further challengers get the same treatment. A separate reader checks each complete finalist against the prompt, with up to two targeted corrections. An alternative must beat the standing story in both eligible anonymous reading orders to replace it. The ordinary Writer's preparatory drafts are archived under `anchor`; the three to five developed finalists and their selection are filed separately. [Writer implementation](../../alternate_writer.py) · [Prompt check](../../prompt_review.py)

Three earlier candidates supplied the authors with planned endings. In the first experiment all three tattoo drafts still invented a river gate or spillway, even though the women made different decisions. Editing the plans removed most outright repeats, and checking completed manuscripts restored missing requirements. The readers still consistently chose the previous Writer's finished stories. Keeping one strong freely written story and letting the other writers discover their endings changed that result. [First plans](../distinct-stories-2026-12-05/REPORT.md) · [Edited plans](../grounded-stories-2026-12-05/REPORT.md) · [Checked manuscripts](../prompt-grounding-2026-12-05/REPORT.md)

## The selectable drafts

The three initial options give three possible pairs per prompt. The first two rows count pairs; the last counts individual drafts.

| Anonymous reading across 20 prompts | Previous Writer | New Writer |
|---|---:|---:|
| Same invented predicament and decisive act, out of 60 pairs | 16 | 0 |
| Substantial shared invented setup or backstory, out of 60 pairs | 52 | 26 |
| Material prompt miss, out of 60 manuscripts | 7 | 1 |

The remaining miss involved a dragon egg. One story hinted at the mother's elvish identity through her age but never established it, and softened the egg's objections to the manual. The broader setup measure also caught similarities the strict plot measure missed. In two guardian drafts, an industrial freight connection becomes the way to evacuate people. [All six direct-prompt slates](READINGS.md#the-three-candidate-drafts-on-the-six-direct-prompts)

**Living Ink.** The three choices were a woman who concealed her father's warning at a floodgate, a woman who carried the west wind in her body for twenty-four years, and a gate angel who wore the woman’s brother’s coat to be counted as a disappearing city’s thousandth resident. The gate story still won. Two drafts involved a city gate, even though the lie and what the angel does about it changed. [Read the complete tattoo drafts](DIRECT-DRAFTS.md#living-ink) · [Finished stories](WINNERS.md#living-ink)

**The guardians.** The incumbent trapped an eel in a flooded dry dock. The alternatives included a neighborhood coming loose from a quarry lift and residents escaping through the sponsor's property-return portal. A fifth draft won. A mother gargoyle is tearing at a hotel to reach her chick, which the sponsor's billboard keeps illuminated. The powerless guardians use a cinema curtain to let it move, and stay live until someone answers for every room. The broadcast and the sponsor's presence now matter all the way to the ending. [Read the complete guardian drafts](DIRECT-DRAFTS.md#the-guardians) · [Finished stories](WINNERS.md#knock-it-home)

## What the independent readers chose

The readers received complete anonymous manuscripts in both orders. Twelve winners had exactly the same text as the previous Writer. Among the other eight, four were independently invented alternatives and four retained the incumbent story with changes to its prose or prompt details. Identical manuscripts count separately below.

| Comparator and reader | New Writer | Comparator | Orders split | Identical |
|---|---:|---:|---:|---:|
| Previous Writer, plain reader | 5 | 1 | 2 | 12 |
| Previous Writer, seven-question reader | 3 | 2 | 3 | 12 |
| Single plain draft, plain reader | 13 | 3 | 4 | 0 |
| Single plain draft, seven-question reader | 17 | 2 | 1 | 0 |

The plain reader gave the new Writer two agreed wins and no losses on the six direct prompts. On the fourteen public study prompts it gave three wins and one loss. On the last four additions it preferred the new Writer once over the incumbent, with the other three manuscripts identical. Against the single draft it preferred the new Writer on all four. All twenty prompts were shared with the preceding experiment. This is a targeted development comparison using model readers. Jamie's own blind choices have not been measured. [Prompts](prompts.json) · [Frozen protocol](PROTOCOL.md) · [Counts](results.json)

The seven-question ballots show a tradeoff among the eight manuscripts that actually differed. The new versions were often easier to follow and funnier. More often, the older story felt bigger or had more heart.

| Reader's question, changed manuscripts only | New Writer | Previous Writer | No agreement or difference |
|---|---:|---:|---:|
| Easier to follow | 5 | 1 | 2 |
| More heart | 2 | 4 | 2 |
| Made the reader laugh more | 4 | 2 | 2 |
| Dialogue made more sense | 3 | 1 | 4 |
| Felt like the bigger story | 0 | 6 | 2 |
| Stronger payoff | 3 | 3 | 2 |
| Delivered more of the prompt | 4 | 3 | 1 |

## What still repeats in the winners

Each collection reader received all twenty winning manuscripts with their prompts in one request. The reverse reading changed the order. Each book contains 190 possible cross-prompt pairs.

| Reading of the whole book | Previous Writer | New Writer |
|---|---:|---:|
| Repeated plots, forward order | 13 | 12 |
| Repeated plots, reverse order | 11 | 9 |
| Repeated plot pairs identified in both orders | 8 | 8 |
| Substantial shared invented setups, forward order | 31 | 22 |
| Substantial shared invented setups, reverse order | 22 | 16 |

The new guardian and frog winners both reveal that a creature threatening a community is protecting its young. The guardian and dragon-manual winners both require someone to cut off the light so a young creature can move. The parenting post and the veteran's locked smile both evacuate passengers through a narrow opening in a flooding vehicle. On Mars and in the deep sea, a parent steers a trapped daughter toward an exit that the expedition cannot see. The comic voices also share dry literal replies, and family farewells still crowd out some lighter premises. The fish-sensing fisherman and the empty Atlantic both retain the marine setting their authors requested. [Eight recurring pairs and the reader's observations](READINGS.md#candidate-winners-that-repeated-a-plot-in-both-readings)

The change gives the selector materially different stories more often. The eight repeat pairs that survived both collection readings limit what this trial establishes about the books a reader would get over time.

## Reproduce the comparison

Run `py -3.13 -X utf8 writer/evaluations/independent-stories-2026-12-05/results.py --replay` to check the generation requests, preserved stories, ballots, selection decisions, individual and group readings, and the matched reading copy offline. The archive contains the underlying anchor drafts as well as every finalist and challenger. [Archived evidence](readings.zip)
