# How other AI writing tools build a story

Looked up on 25 November 2026, after Jamie read "You May Keep the Shires" and called it good but not great. The tools are the ones on Novelmint's comparison list. This note records what they do and what the Agent then did differently. The staged pipeline in `CLAUDE.md` and `pipeline/` was built from it the same day.

## What the tools have in common

**They plan in layers and look at the plan before any prose exists.** Sudowrite's Story Bible runs braindump, synopsis, genre and style, characters, worldbuilding, outline, scenes, then draft, with each layer made from the one before. Before it drafts, it checks the scene list and suggests splitting a scene that tries to do too much. Novelcrafter has a plan of acts, chapters and scenes. Squibler and AIWriteBook go outline, then characters, then chapters.

**They write prose in small pieces from a specific instruction.** Sudowrite's older beats each became 200 to 300 words. Novelcrafter's guidance is one moment per beat: a whole scene in one instruction comes out rushed, and a vague instruction makes the model invent things and tie the scene up neatly. When a piece is poor, the advice is to retry, sharpen the instruction, or write several versions of the same moment and combine the best parts.

**A standing story bible goes into every generation.** Sudowrite re-reads its Story Bible each time. Novelcrafter's Codex adds each character's entry whenever that character is mentioned, which is how two people in a conversation come out sounding different. Sudowrite's own advice is to keep character cards short, because long cards come back as long explanations in the prose.

**Voice is set by example.** Sudowrite takes up to 1,000 words of sample prose. NovelAI steers with a header naming an author, title, tags and genre, and uses models trained on literature. Novelcrafter tells authors to write the opening themselves, and to write dialogue by hand.

**The author chooses at every step.** All of them describe the AI as a co-writer. Sudowrite's Muse and NovelAI's models are also trained for fiction, which this Agent cannot copy.

**Novelmint adds real readers.** Readers rate each chapter on enjoyment, pacing and characters, and the ratings shape the next chapters.

## What the Agent did differently before the rebuild

- One writer went from prompt to a finished story of six or seven thousand words in a single pass. No plan was written down or checked.
- Every check happened after the whole story existed, when a fault in the plan could only be patched.
- `characters.md` and `settings.md` were written after the story, for the image stage. The writer never worked from them.
- Voice was described in the writer's instructions. No sample was shown.
- Jamie chose once, between finished stories.

## What the process on `main` had already tried

Before the collection was reset, `main` ran a staged process from one skill of about 7,000 words: three takes, an outline with scene briefs, outline readers and a fidelity gate, two trial openings, drafting one scene at a time, cold readings, a line edit and final readings. So staging by itself is not new here. What that process did differently from the tools, and from the pipeline built on 25 November:

- The writer chose the take, and chose the voice after two readers had said which opening they would keep reading. None of its twelve steps was a choice for Jamie.
- One writer wrote every scene in turn and read its own work. No scene was checked by anyone else before the next was built on it.
- The outline was one dense document in the language of criticism. Its fields had names like "dialogic medium" and "rhetorical ownership".
- People were a table of names and roles, and how they talk was described in the outline's voice notes. There were no cards with sample lines for each person.

## Sources

- Sudowrite: <https://sudowrite.com/blog/how-sudowrite-works/>, <https://sudowrite.com/blog/story-bible-template/>, <https://docs.sudowrite.com/using-sudowrite/1ow1qkGqof9rtcyGnrWUBS/scenes--draft/49p5MTVxTKkVFEC5rVUzpY>, <https://docs.sudowrite.com/using-sudowrite/1ow1qkGqof9rtcyGnrWUBS/beats--chapter-prose/v7UCtPmdHTU9mkwFKCutw2>, <https://docs.sudowrite.com/using-sudowrite/1ow1qkGqof9rtcyGnrWUBS/sudowrite-muse/4k9bFDMSyic6mFPkYFHrkZ>, <https://sudowrite.com/blog/sudowrite-complete-workflow/>
- Novelcrafter: <https://www.novelcrafter.com/courses/ultimate-beginners-guide/improving-ai-output-for-scene-beats>, <https://www.novelcrafter.com/blog/writing-with-story-beats>, <https://kindlepreneur.com/novelcrafter-review/>
- NovelAI: <https://docs.novelai.net/en/text/lorebook>, <https://docs.novelai.net/en/text/editor/storysettings>, <https://tapwavezodiac.github.io/novelaiUKB/Starting-your-first-story-in-NovelAI.html>
- Squibler: <https://knowledge.squibler.io/32fb7a90a89480cf8503caef458721fb>
- AIWriteBook: <https://www.g2.com/products/aiwritebook/discuss>
- WriteInAClick: <https://www.stork.ai/en/writeinaclick>
- Type.ai: <https://www.g2.com/de/products/type-ai/discuss>
- Novelmint: <https://huntscreens.com/products/novelmint> (a third-party listing; Novelmint's own comparison pages were not reached)
