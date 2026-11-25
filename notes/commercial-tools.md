# What the commercial tools do, and what was taken from each

Written on 25 November 2026. The earlier notes covered the drafting tools' main features (`writing-tools-research.md`) and the research systems (`machine-comparison.md`). This one goes through the products authors pay for, including the ones that do not write at all, and lists the working parts each has. For each part it says whether the pipeline already had it, and what was added.

The surprise of this pass was where the machinery is. The one-click drafting tools have very little. The products with real working parts are the manuscript analysers, which only read, and the interactive-fiction products, which have spent years learning where in a prompt an instruction has to sit.

## Manuscript analysers

**AutoCrit.** More than twenty-five reports in five groups: pacing and momentum, dialogue, strong writing, word choice, repetition. They count sentence and paragraph variation, how much of the text is dialogue, dialogue tags, adverbs, passive constructions, showing against telling, clichés, filler words, sentence starters, generic descriptions, and words and phrases repeated close together. Its selling point is that none of this is judged against a rule: every count is compared with published fiction in the author's genre, or with a named author. Its Story Analyzer also rebuilds a premise and beat sheet from the finished manuscript, so the author can see what they actually wrote.

**ProWritingAid.** Twenty-five reports, several with stated targets: glue words under 45% of a sentence, fewer than 30% of sentences starting with a pronoun, a report of words repeated close together, a pacing report that marks slow passages by paragraph length and absence of dialogue, a dialogue-tags report, and a sensory report that sorts descriptive words by sense.

**Marlowe (Authors A.I.).** Fifteen sections, compared against a corpus of published novels: a plot graph of rises and falls, the spacing of story beats, a pacing graph, dialogue against narrative (it puts popular novels at 25 to 35% dialogue), repeated phrases, adverbs, passive verbs, sentence statistics. It says successful authors vary their pace and that a plot line that never crosses the midline is a dull story.

**Fictionary.** A checklist of 38 things to settle for every scene, in three groups. For character: whose scene it is, what they want, what happens if they fail. For setting: place, time, objects, each of the five senses, weather. For plot: the scene's name and purpose, how it opens and closes, whether the reader is anchored in time and place, the entry hook and the exit hook, tension, conflict, what is revealed.

**Jellybooks.** Not a writing tool. It measures real readers: what share finish a book, and the chapter at which the rest stop.

### Taken

| Their part | Here |
|---|---|
| Counts compared with published fiction, not with rules | `tools/norms.json` holds each count's average and spread in 117 samples of published fiction, and `tools/tells.py` marks a scene only when it falls outside them. `tools/calibrate.py` rebuilds the norms from any books in `shelf/`. |
| Dialogue share, slow stretches, close repeats, pronoun starts, tags other than "said", adverbs, passive verbs, vague words, glue words, the five senses | All added to `tools/tells.py`. |
| A pacing graph | `tools/pace.py`: words, speech, sentence length and quiet stretches for each scene, with a mark when every scene moves at one pace or the climax is the slowest. |
| The outline rebuilt from the manuscript | A summariser reads the finished story blind and tells it back. `tools/compare_plan.py` sets that beside the plan and marks where they differ, and whether the story states its own meaning. |
| Entry hook, anchoring, opening and closing types, senses for each place | Scene cards have `Opens on`. Setting cards have `Smells and feels`. The scene checker tests that the reader knows who, where and when within a hundred words. The pack tells each writer how earlier scenes opened. |
| Where readers stop | Every reader names the paragraph at which they would have put the story down. `tools/needle.py` reports it, and the editor deals with it first. |

Setting the limits from published fiction corrected two of the earlier rules of thumb, which would have flagged about half of all published samples. It also gives the counts a scale: a 2,000-word sample of published fiction trips one or two of them on average, and only about one sample in sixteen trips five.

## Interactive-fiction products

**NovelAI, AI Dungeon, KoboldAI.** All three build the model's context from named parts, and all three document the same rule. Standing memory goes at the top, where it has a weak, steady effect. The author's note goes a few lines from the end, because what the model reads last steers it hardest. AI Dungeon adds a warning about the standing memory: anything written there primes the model to bring it up, so it should hold only what the author wants mentioned.

**Taken.** The scene pack is now ordered by pull. Background is at the top. The next scene's card, which used to come last, is in the middle. The scene's own card is at the bottom, and under it are six lines, built by script from the card, repeating what must not be missed: where it opens, what is said aloud, what is held back, where it stops. The writer is told to read the earlier scenes and the voice first and the pack last.

## Story-structure products

**Subtxt and Dramatica.** A commercial platform built on one theory of story. Two of its parts are simple enough to use without the rest. First, an ending is two answers and not one: whether the goal is reached, and whether the central person is better or worse for it. That gives four endings, and the two mixed ones are the ones a model rarely chooses. Second, a story needs a person who meets the same trouble in the opposite way and whose presence makes the central person's way harder to keep up. The platform's authors say that in machine drafts this person tends to turn into someone who gives agreeable advice.

**Taken.** `tools/draw.py` now draws, for each take, whether the central person gets what they wanted, separately from how they end up, and makes sure at least two of the four are mixed. The premise records `Gets it` and `Other way`. The script warns when the climax does not match, and when a plan both wins and ends well. The plan checker has a test for the person who stands for the other way.

**Not taken.** The full model has dozens of linked story points. The survey of open-source projects found that the finer the planning layers, the more formulaic the result.

## Drafting tools

**Sudowrite.** Beyond what the first note covered: Describe offers sensory detail for a chosen moment, one sense at a time. Expand lengthens a passage that feels rushed. Rewrite has set modes, one of them "show, not tell". Its documentation names a Saliency Engine that tracks story-critical details and a Chapter Continuity memory, without saying how either works. The senses went into the setting cards and the counts. The rest the pipeline already does with scene budgets, the scene checker and the list of what each scene establishes.

**Novelcrafter.** Codex progressions: a change to a character or place is attached to the scene where it happens, and the model sees it only from that scene on. The pipeline's `established.md` and the players' "what has happened to you so far" already work this way.

**Raptor Write (Future Fiction Academy).** Teaches a fixed chain: story seed, a required-data layer, story bible, chapter plans, drafting with a rolling update of the story's state. The same shape as this pipeline, for novels.

**Squibler, and the other one-click tools.** A short prompt becomes an outline on a standard structure, and the outline becomes chapters, or a whole manuscript at once. There are stored story elements the model refers to. Neither the reviews nor its own pages describe a checking stage. Nothing was taken.

## Not taken, from any of them

- **A single score for the manuscript.** Reviewers of AutoCrit report well-rated published books scoring a D. The counts here mark lines to reread and nothing more.
- **Beat sheets by genre.** See the earlier note: three turns were taken because they have a measured result, and templates were not.
- **Sampling controls, banned tokens, trained style modules.** NovelAI has all three. This harness reaches the model through instructions only.

## Sources

- Fictionary's 38 story elements: <https://prowritingaid.com/art/2319/edit-smarter-and-faster-with-the-38-story-elements.aspx>, <https://fictionary.co/journal/ten-elements-of-a-story-you-should-know>
- AutoCrit: <https://kindlepreneur.com/autocrit-review/>, <https://www.autocrit.com/editing/support/the-new-summary-report/>, <https://www.autocrit.com/autocrit-vs-prowritingaid/>
- ProWritingAid's reports: <https://medium.com/personal-growth/what-are-the-25-writing-reports-in-this-editing-tool-anyway-e569fd0e167d>
- Marlowe: <https://www.thebookdesigner.com/marlowe-a-i-for-novels-does-it-measure-up-to-its-namesakes/>, <https://authors.ai/?p=12>
- Jellybooks: <https://www.jellybooks.com/about/jellybooks-radar/key-performance-indicators?locale=en>
- NovelAI context: <https://tapwavezodiac.github.io/novelaiUKB/Context.html>, <https://docs.novelai.net/ja/text/editor-jp/storysettings/>
- AI Dungeon context: <https://help.aidungeon.com/how-do-i-manage-context>, <https://help.aidungeon.com/faq/plot-essentials>, <https://help.aidungeon.com/faq/what-goes-into-the-context-sent-to-the-ai>
- KoboldAI: <https://github.com/KoboldAI/KoboldAI-Client/wiki/Memory,-Author's-Note-and-World-Info>
- Dramatica and Subtxt: <https://dramatica.com/blog/a-story-can-sound-human-and-still-not-know-what-it-means>, <https://dramatica.com/blog/ai-shouldnt-write-the-story-for-you-it-can-still-help-you-find-it>
- Sudowrite: <https://docs.sudowrite.com/getting-started/dQph1snuwbfMWG9wRjsNug/glossary/1Symu5y4wtu65nQVYHjhxa>, <https://sudowrite.com/llms.txt>
- Novelcrafter progressions: <https://www.novelcrafter.com/docs/codex/additions/>
- Raptor Write: <https://future-fiction-academy.teachable.com/courses/category/ink-code>
- Squibler: <https://reedsy.com/studio/resources/squibler-review>, <https://www.squibler.io/ai-novel-idea-generator/>
- The published-fiction norms were computed from the fiction categories of the Brown corpus (1961). Only averages are stored.
