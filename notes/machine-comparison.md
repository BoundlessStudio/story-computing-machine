# How this machine compares with other story machines

Third pass, 25 November 2026. The first pass (`writing-tools-research.md`) looked at what the commercial tools offer an author. The second compared how story machines describe themselves. This pass went a level down: the code and prompts one of them runs, the studies in which people judged machine stories against professional ones, and the methods that have a measured gain. The pipeline was changed the same day. The last section says what is still unproven.

## 1. What the evidence says

Sorted by how much weight it will bear.

### Judged by people

| Study | What was compared | What they found |
|---|---|---|
| Chakrabarty et al. 2024, "Art or Artifice?" | 48 short stories, by New Yorker authors and by three models, put through 14 pass-or-fail tests by ten writers | Professional stories passed 85% of the tests. The best model passed 30%. The widest gaps: a story that works on two levels (89% against 3 to 11%), originality of form (64% against 0 to 8%), an ending that feels earned (92% against 8 to 33%), a turn that is surprising and fitting (89% against 11 to 31%). Models asked to apply the same tests barely agreed with the writers. |
| Tian et al. 2024, "Are LLMs capable of human-level narratives?" | Human and model stories, measured for arc, turning points and suspense | Model stories are happier and flatter. More than half go wrong and then come right, and a plain fall is rare (1.3% of model stories against 14.6% of people's). The major setback and the climax arrive too early, and the gap in suspense widens from the midpoint to the end. Marking the point of no return, the setback and the climax in the outline raised the share of readers preferring the story from 14% to 44%, and for suspense from 8% to 48%. Naming the arc and its rises and falls made the stories more varied (68% against 23%). |
| Xie and Riedl 2024, "Creating suspenseful stories" | A planning method against plain generation and an earlier plan-and-write system | Plan by asking what the person would try first, why it fails, what they would try next, until one way is left. Readers found the results more suspenseful (85% against 12%) and more enjoyable (68% against 19%). Planting a small sign of each failure beforehand was preferred. |
| Chakrabarty et al. 2025, "Readers prefer outputs of AI trained on copyrighted books" | Trained writers against models imitating fifty award-winning authors, judged blind | With prompting alone, twenty sample passages included, readers trained in writing preferred the human text by odds of about seven to one. General readers slightly preferred the model for quality. When a model was trained further on an author's whole body of work, both groups preferred the model. |
| Huot et al. 2025, Agents' Room | One-pass generation against separate planning and writing agents | Writers judging pairs preferred the stories with a separate writer for each part. |
| Yang et al. 2022, DOC | Detailed outline against a looser plan | 20 to 28 points better on coherence, relevance and interest. |
| Chakrabarty et al. 2025, "Can AI writing be salvaged?" | 8,035 edits by eighteen professional writers to model prose | Seven kinds of edit, the same across model families: cliché, needless exposition, purple prose, poor sentence structure, vagueness, awkward wording, slipped tense. |

### Judged by models, so weaker

- **HoLLMwood (2024).** Characters played by separate agents, then written up. With role-play the result was preferred three times in four, most of all for being interesting. An editor's notes on the characters and the outline, two rounds at most, were preferred even more often.
- **Role-play then rewrite (2025).** A director names who speaks next; each character agent has its own goal and memory; ten turns at most; then the transcript is rewritten as prose in the order the story presents things. Ranked ahead of Agents' Room and Dramatron.
- **LitBench (2025).** The best off-the-shelf model judge agreed with human preference between two stories 73% of the time.

### On sameness

- **Echoes in AI (2025).** Stories a model writes from one prompt share plot elements; human stories from that prompt do not.
- **Hamilton and Mimno (2026).** In 20,000 stories from four models, 88% contained one of eleven stock words. "Elias" was in 27% and a lighthouse in half.
- **Thennal and Hatzel (2026).** Telling a model to be different from its earlier stories, and raising its temperature, made little difference. Outlines, drawn shapes and material supplied by a person were not tested.

### What a working machine's authors report

The open-source survey (`awesome-story-skills`) collects lessons from several hundred projects. The ones that bear on this machine:

- Self-review is biased. One project reviews with a different model family, blind.
- Choosing between candidates may matter more than editing. The authors of Re3 report that turning editing off costs little, and that producing one candidate with no choice clearly hurts.
- Loops need exits: a cap on rounds, a stop when nothing improves, and a revision kept only if readers prefer it.
- Revisions drift. Change only the marked paragraphs, and fix a fault at the layer where it began.
- Lists of banned words breed substitutes. One project keeps three writing instructions and moves every prohibition into scripts run afterwards.
- Rewording the surface barely helps. Structure comes first: do not state the theme, loosen the chain of causes, delay what is revealed.
- A sample of an author's prose helps with vocabulary and register and not much else. Store patterns and not text.
- Simulated characters sprawl unless the plot has places it must pass through, and what each character knows has to be kept apart by what they are handed, not by asking them to pretend.
- Scripts catch the faults they were written for. A single careful read with a ledger found 191 that five rounds of automatic editing had missed.

## 2. How autonovel is put together, from its code

Read from `draft_chapter.py`, `compare_chapters.py`, `gen_revision.py` and `CRAFT.md`.

- **Two models.** Chapters are written by one model at a high temperature and judged by a stronger, different one at a low temperature.
- **What a chapter's writer is handed:** the voice file, this chapter's outline entry, the first ten lines of the next entry, the last two thousand characters of the chapter before, and the world and character files. It is told to hit every numbered beat and to plant what the entry lists.
- **The instructions grow.** Of the twenty-four rules in the drafting prompt, eleven are patterns that checks flagged in earlier chapters, down to "end this chapter differently from the others". What the machine catches is fed forward to the next writer.
- **Judging is a forced choice.** Two chapters, no ties allowed, and the judge must quote the passage that decided it. A tournament of such choices ranks the chapters and the weakest are rewritten.
- **Revision uses the old draft as material:** keep what works, cut what does not, from a specific brief.
- **Its craft file** is a set of countable rules. Scenes end "yes, but", "no, and", "no, but" or "yes, and", and most middle scenes should be one of the first two. Nothing in the climax may be new. And a named fault, the stability trap: machine stories resolve too fast, avoid loss that cannot be undone, and keep one emotional temperature.

It also relies on a percentage beat sheet (Save the Cat). That was not taken: see section 4.

## 3. Stage by stage

| Stage | What the others do | What changed here in this pass |
|---|---|---|
| 1. Takes | Several candidates at the outline stage. Naming an arc makes model stories more varied. | `tools/draw.py` draws a shape (rises and falls) and a starting point for four of the five takes by dice, leaves out the default shape, and makes sure two end badly. Each take says what is lost for good. |
| 2. Plan | Turning points marked in the outline. Try, fail, try the next best thing. Try-fail outcomes per scene. Nothing new in the climax. | The planner builds the middle from tries that fail. Every scene card has an `Outcome` and a `Turn`. The premise states a shape, a cost and what the story is about underneath. The script checks that someone fails, that the three turns are present, in order and late, that the last scene brings in nobody new, and that no name is a stock one. The checker has twenty tests. |
| 3. Voice | Five trial passages. The author's own opening carries the voice. | One of the three openings must take a risk with form. The user is told that any line they change in the chosen opening carries through the story. |
| 4. Scenes | Each chapter's writer sees its own entry and the next. Flagged habits are fed forward. Two candidates and a choice. Characters played separately, then written up. | Full and heavy scenes are written twice and chosen blind (`tools/blind.py`). For heavy scenes the second version is written from a table read: each person played by an agent holding only their own sheet. The pack lists how earlier scenes ended and the habits counted in them, and no longer carries the line saying what the story means. |
| 5. The whole | A panel answering fixed questions. A forced cut. Keep a revision only if it is better. | Three readers and a cutter mark paragraphs by number, and `tools/needle.py` adds up where they agree. One reader reads as the owner of the bookshelf in `taste.md` and names what the nearest book has that this lacks. A revision is kept only if a blind chooser prefers it; otherwise `tools/assemble.py --restore` puts the earlier scenes back. |
| Judges | A different model from the writer. | Everyone who judges runs on a different model from everyone who writes. |

## 4. Looked at and not taken

- **Percentage beat sheets.** autonovel checks fifteen beats against percentage marks. Screenwriters who tried a system built on story templates called its output formulaic, and the survey's authors say the same of stacked story templates. Three turns were taken, because those have a human-judged result behind them, and no more.
- **Scores from a model judge.** Model judges did not track expert judgement of creativity at all, and in the survey's blind test could not tell human writing from machine. Here judges choose between two things, count, or point at a paragraph.
- **Ban lists in the writer's instructions.** They breed substitutes. The stock-phrase list stays in a script that runs after writing. Only habits counted in this story's own accepted scenes are passed forward, and as structure, not as words.
- **Deliberately broken speech.** autonovel asks for stumbles and trailing off. Stories were sent back here because the talk could not be followed.
- **A corpus of an author's prose.** It cannot be reproduced here, and the evidence is that samples in the prompt do not get past trained readers.
- **Free-running character simulations.** They sprawl. The table read is one scene, eight turns each, and passes through the steps on the scene's card.

## 5. What is still unproven or out of reach

- **No story has been through this machine.** The scripts are tested on a made-up plan. The instructions are untried, and the table read most of all: its evidence was judged by models.
- **The ceiling.** With prompting alone, trained readers preferred professional writers by a wide margin, and the only reversal came from training a model on an author's books. That cannot be done here. The honest aim is a story much better than the default on the things with measured gains: tension, the ending, talk that makes sense.
- **Model judges are right about three times in four** on which of two stories people prefer. That is why choices here are blind, forced, and made between two things, and why the user chooses the take and the voice.
- **It costs more.** Most scenes are written twice, heavy scenes need a table read, and there are four readers. A cheaper run writes full scenes once.
- **A drawn shape may fit a prompt badly.** The take writer may say so and use the nearest that fits.

## Sources

- Art or Artifice: <https://arxiv.org/abs/2309.14556v3>
- Are LLMs capable of human-level narratives: <https://arxiv.org/abs/2407.13248v2>
- Creating suspenseful stories: <https://arxiv.org/abs/2402.17119>
- Readers prefer outputs of AI trained on copyrighted books: <https://arxiv.org/abs/2510.13939v4>
- Agents' Room: <https://arxiv.org/abs/2410.02603v2>. DOC: <https://arxiv.org/abs/2212.10077>. Re3: <https://arxiv.org/abs/2210.06774v2>
- Can AI writing be salvaged: <https://arxiv.org/abs/2409.14509>
- HoLLMwood: <https://arxiv.org/abs/2406.11683>
- Role-play then rewrite: <https://preview.aclanthology.org/anlp-naacl/2025.in2writing-1.9.pdf>
- LitBench: <https://arxiv.org/abs/2507.00769v1>
- LLM evaluators recognize and favor their own generations: <https://arxiv.org/abs/2404.13076v1>
- Echoes in AI: <https://arxiv.org/abs/2501.00273?context=cs>
- Elias in the Lighthouse, Again: <https://arxiv.org/pdf/2605.26492>
- Do LLMs always tell the same stories: <https://www.alphaxiv.org/abs/2606.17350>
- Verbalized Sampling: <https://arxiv.org/abs/2510.01171v3>
- autonovel: <https://github.com/NousResearch/autonovel>
- awesome-story-skills, method survey: <https://raw.githubusercontent.com/UnderleveledBuilder/awesome-story-skills/main/METHODS.en.md>
- George Saunders on revision: <https://georgesaunders.substack.com/p/office-hours-dc7>
- Kowal's length formula: <https://writingexcuses.com/?p=6984>
- Novelcrafter on beats and context: <https://docs.novelcrafter.com/en/articles/8675715-crafting-beats>, <https://www.novelcrafter.com/help/faq/ai-and-prompting/codex-context-in-prompting>
