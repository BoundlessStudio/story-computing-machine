# Stories

The stories are unrelated books in one library. Nothing connects them unless the user links one to another in its prompt.

Each folder under `stories/` holds one writing prompt and, once it has been run, the story built from it:

- `prompt.md` is the user's request, with any later directions. Plain text is the user's own words. A blockquote is what they were replying to.
- `art/references/` holds the images supplied with that prompt, if any.
- `obvious.md` holds the story most writers would make of the prompt, written down so that it is used on purpose or not at all.
- `draw.md` holds the shape and starting point a script drew for each of takes 2 to 5.
- `takes.md` holds the five takes the user chose between.
- `bible/` holds the plan's standing facts: `premise.md`, `world.md`, a card for each person in `characters.md` and each place in `settings.md`, and `established.md` for facts fixed during the writing. When the story is finished, the character and setting cards describe it as written and are the references for generating images.
- `outline.md` holds one card per scene.
- `voice/` holds the three openings the user chose between, and `voice.md` the one they chose.
- `scenes/` holds the story, one scene per file.
- `story.md` is the scenes joined, and is what to read.
- `progress.md` records what was chosen and which checks each step passed.
- `earlier/` holds any previous attempt at the same prompt.

Most folders hold only a prompt so far. Prose, outlines, notes, ratings and generated art from before the collection was reset are still in Git history on `main`.
