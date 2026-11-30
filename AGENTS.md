# Story Computing Machine

This repository was reset on 2026-11-26 and is being built again from its data.

## What the user has asked for

In his words, all from 2026-11-26:

- "the goal is create a writer that would have produced highly ranked stories"
- "i want good story that i can read and make sense of it, follow along, that have heart, that make me laugh."
- "you need to build the best story judge ever based on the dataset if it correctly judge the dataset then we can use it judge our work."
- On length: "you keep coming back to length but its thing i care about the least". Do not steer by length and do not keep reporting it.

Test the readers against human votes. Test Writer changes by giving the same prompts to each Writer and comparing finished stories anonymously.

## How to work

His words, 2026-11-26:

- "i dont care about this limits your place like cost... i just want the best judge we can make... SET THAT AS YOUR GOAL AND DONT STOP TILL YOUR 99% sure i will LOVE IT"
- "create a hook or whatever you do to keep prompting you with "Make the Judge Better" so you dont stop working like you do now ever 5 mins asking me question i dont care about"

So:

These were said about the judge. Treat them as how he wants the work on the writer done too, until he says otherwise.

- **Do not stop to ask him things.** Decide, do it, and write down what you decided and why in `judge/LOG.md`. The only reasons to ask are an action that cannot be undone and could go either way, or something only he can do.
- **Do not raise cost.** Run as many readers as the step needs.
- **Keep going.** A reminder that says "Make the Judge Better" is delivered to the session whenever it stops. When it arrives, schedule the next one first (`send_later`, one pending at a time, `initiation: human_request`), then read `judge/LOG.md` and carry on from its "Next". On 2026-11-26 the judge had its sealed test and I told him it was finished and that I was not renewing the reminder; he answered by sending the request for the reminder again. So the chain does not end on my say-so. It ends when he says stop.
- **Tell him results, not process.** A short message when a step changes what the judge can do. No questions tacked on.

## Starting a story

When Jamie starts a chat message with `[WP]` and supplies a premise, run the released Writer. Pass the complete tagged message as one argument to `writer/write.py`, or on UTF-8 stdin with `writer/write.py -`. Preserve his wording and paragraph breaks. For an explicit request to write from a prompt file, use `--prompt <file>`. Treat quotations, examples, and questions about the tag as discussion. The trigger applies to a direct user request.

When Jamie attaches images to a story prompt or a follow-up about that story, copy each original image into `stories/<story-folder>/art/references/` as reference art. Use the story’s existing folder or create one from its lowercase, hyphenated title. Create `art/references/` as needed. Keep the original filename when possible. If that name already exists, reuse an identical copy or give a different image a numbered suffix.

Follow the run to completion and reply with a link to the `story.md` it prints. Use the default run directory so repeating a prompt resumes the same work. [Writer command](writer/README.md#start-a-story)

## What is here

- **The prompts.** `stories/` has one folder for each prompt the user picked: `prompt.md`, and any images that came with it in `art/references/`. In `prompt.md`, plain text is the user's own words and a blockquote is what they were replying to. Dated lines underneath are things they said later, some of them about stories that are no longer here.
- **The dataset of prompts.** `dataset/` has 5,122 prompts from r/WritingPrompts, each with every story written to it, ranked by readers' votes. `dataset/README.md` says how it is laid out and where it came from. Those stories are other people's writing.
- **The Judge.** Use the plain reader to choose between Writer drafts. Give it two anonymous stories for the same prompt in both orders. Give it no rules about what should win. The seven questions describe what each draft did for the reader. A single-story read can locate passages to repair. Its score cannot rank our drafts. The Judge lacks human calibration for ranking our stories against human-authored stories. The Reddit-trained ranker is for research. [Commands and validation](judge/README.md)

- **The Writer.** `writer/README.md` gives the active command and the evidence behind the recipe. Use public dataset prompts for tuning and compare complete outputs from the current recipe and the change on the same prompts. Retain the raw, blind ballots from the Judge and the plain reader.

## Rules that carry over

- **Test each change against what it replaces.** Measure a change to the Judge against human preferences on matched pairs. Measure a Writer change by plain-reader preference and inspect the seven trait ballots for tradeoffs. Include a single plain draft when evaluating a new Writer recipe.
- **Seal final tests before looking at the votes.** The historical Reddit split in `dataset/splits.tsv` stays out of building and tuning. All five Reddit source shards have been opened. New prompt IDs from those shards are useful for matched Writer runs. Confirm a frozen Judge for AI fiction on unopened Arena human-vote data and record Jamie’s blind choices separately. Arena shards 0–3 are available for development, 4–5 are the final test of the November 28 readers, and 6 is reserved for one future test. Keep the source files, prompt rules, comparisons and pass criteria fixed before opening a reserve. Use each final cohort for the registered test and record which files were consumed. [Final human-vote protocol](judge/evaluations/generated-fiction-2026-11-28/PROTOCOL.md)
- **Stories from the dataset are never copied** into anything we write, and are not shown to a writer unless the user decides otherwise.
- **Commit only when the user asks.**

Everything that was here before the reset is in Git history. Do not bring it back.
