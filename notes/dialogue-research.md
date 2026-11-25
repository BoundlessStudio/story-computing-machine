# Why the Agent checks dialogue the way it does

> The stories named in this note were written by the earlier one-pass process. They were taken out of the collection on 25 November 2026, when the Agent was rebuilt in stages. The dialogue rules and the check described here live on in `pipeline/4-scene.md` and `pipeline/4-scene-check.md`.

Notes from a web search on 2026-11-24, made after Jamie sent back three versions of one story with the words "your dialog dose not make sense". A research agent opened every page linked here. The findings are paraphrased. Where the search found nothing solid, this says so.

## What is known

- **The Agent's own readers are the wrong tool for this fault.** Language models asked to judge stories prefer AI-written ones and favour text in their own style. On expert craft tests their verdicts agreed with human experts at about zero, and model feedback often calls a flawed story fine. ([Art or Artifice?](https://arxiv.org/html/2309.14556v2), [LLM Evaluators Recognize and Favor Their Own Generations](https://arxiv.org/abs/2404.13076v1), [Help Me Write a Story](https://arxiv.org/html/2507.16007v1), [The Limits of Automatic Evaluation of Creativity in Large Language Models](https://arxiv.org/abs/2608.23705))
- **Telling a model what to avoid works poorly.** Ban lists in a prompt do little, and a model told not to mention something often still does. Stating the target and checking the finished text works better. ([Antislop](https://arxiv.org/html/2510.15061v1), [Suppressing Pink Elephants](https://ar5iv.labs.arxiv.org/html/2402.07896))
- **Choosing between two versions is the most reliable judgment a model makes about fiction.** The best untrained judge matched human preference in about 73% of pairs, and ratings of a single story are much weaker. ([LitBench](https://arxiv.org/abs/2507.00769v1), [Do Language Models Enjoy Their Own Stories?](https://arxiv.org/html/2405.13769v1))
- **Separate agents playing each character are not a proven fix.** The systems that do this were scored only by other models, and none measured dialogue. ([HoLLMwood](https://arxiv.org/html/2406.11683v1), [IBSEN](https://arxiv.org/html/2407.01093v1))
- **Self-revision drifts.** A model revising its own work rates the revisions higher than they deserve, and accurate outside feedback counters that. Chains of rewrites converge on the same shapes. ([Pride and Prejudice](https://arxiv.org/html/2402.11436v2), [When LLMs Play the Telephone Game](https://arxiv.org/abs/2407.04503v2))
- **The useful tests come from working writers.** Cover the names and see who is speaking, swap lines between characters, read the scene aloud, and draft a line plain, held-back and witty before choosing. ([Save the Cat: Dialogue Clinic](https://savethecat.com/tips-and-tactics/dialogue-clinic), [Scriptnotes 609](https://johnaugust.com/?p=21438), [Charlie Jane Anders, How Not to Be a Clever Writer](https://gizmodo.com/5881386/how-not-to-be-a-clever-writer))
- **Magazines that publish audio ask for clarity on one hearing.** A listener cannot re-read. ([Clarkesworld guidelines](https://clarkesworldmagazine.com/submissions/), [Escape Pod guidelines](https://escapepod.org/guidelines/short-fiction/))

## What was not found

- No study measures the clipped, cryptic, comeback-driven dialogue that Jamie sent back. Published work describes the opposite fault, dialogue that says too much.
- No validated test exists for whether fiction dialogue can be followed. The dialogue check in `CLAUDE.md` is this project's own, tested only on its own stories.
- Craft teachers disagree about sideways replies and fragments. Some recommend them. The fault is how often, not that they appear at all. ([Sol Stein on dialogue](https://kayedacus.com/2015/08/10/writing-advice-from-the-bookshelf-sol-stein-on-dialogue/))

## What the Agent does about it

1. The writer's brief states the target: plain speech first, the important thing said aloud, a conversation that can be followed on one hearing.
2. A script counts how people talk, so the numbers do not depend on anyone's taste.
3. A dialogue checker restates every exchange in plain words and marks the lines it had to work out. The writer gets the marked lines and the reason for each, never a general note.
4. Readers are asked to choose between versions. Their praise is not treated as evidence.

## What happened when it was tried (24 to 25 November 2026)

The check was run on the three versions of *Daughter of the Sun* that Jamie had sent back, then on five stories written under the new brief.

| Story | Turns marked at first check | Turns marked at last check | Turns of five words or fewer |
|---|---|---|---|
| Daughter 01, old brief | 16 of 96 | not revised | 36% |
| Daughter 02, old brief | 19 of 127 | not revised | 43% |
| Daughter 03, old brief | 13 of 74 | not revised | 40% |
| They Always Go Round (`right-of-way`) | 9 of 140 | 4 of 149 | 24% |
| Him or the Moon (`captive-couples`) | 12 of 90 | 5 of 97 | 26% |
| Free and Uncompelled (`the-renewal`) | 8 of 88 | 2 of 108 | 24% |
| Daughter 04, Nine Miles Round | 7 of 77 | 2 of 95 | 23% |
| Daughter 05, You May Keep the Shires | 8 of 97 | 2 of 103 | 24% |
| Daughter 06, the same story finished | as version 05 | 2 of 105 | 21% |

In one old version a checker could not retell a whole conversation from what was said aloud. In the new stories that happened at earlier checks of two stories and never at a last one.

Two readers ranked all five *Daughter* versions without labels, with the request in front of them. Both followed the conversations in versions 04 and 05 the first time, though one slowed on three lines in 04 that carried rules. Both listed spoken lines they had to work out in the old versions: two and four in 01, and more in 02 and 03. Both still put version 01 first for giving the most of what the prompt promises, because it stays inside the Daughter while she decides. Two other readers, given only `taste.md` and the five new stories, put versions 04 and 05 first and second in opposite orders, and both named 05 as the one they would remember. The dialogue fault and the strength of a story are separate things, and fixing the first did not by itself win the ranking.

Three things went wrong on the way and changed the brief:

1. Telling writers to explain the world in plain words produced briefings. Readers of three stories skimmed long speeches of rules, and one rule was explained three times. The brief now says to explain a rule once, in a few sentences, and to simplify the rule if that is not enough.
2. A strict checker marks some lines that readers love. One writer plainly rewrote two lines that an earlier reader had named as the ones that held them. The brief now lets a writer keep a marked line when the listener would have followed it, or when readers have named it and it can be followed on one hearing.
3. Writers told to differ from earlier versions moved away from the prompt's own centre. Version 04 is told by a crowd and version 05 by the mother, and both ranking readers counted that against them. The brief now says that being different does not outrank the request.

A fresh checker nearly always marks something. Across sixteen checks of stories that had already been revised, one check marked nothing and the rest marked between two and ten turns. Two checkers given almost the same text marked none and two. So the count is not chased to nothing: the pass rule is fewer than one turn in ten, every conversation retold and every speaker told apart, with three checks at most.

