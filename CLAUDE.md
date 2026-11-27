# Story Computing Machine

This repository was reset on 2026-11-26 and is being built again from its data.

## What the user has asked for

In his words, all from 2026-11-26:

- "the goal is create a writer that would have produced highly ranked stories"
- "i want good story that i can read and make sense of it, follow along, that have heart, that make me laugh."
- "you need to build the best story judge ever based on the dataset if it correctly judge the dataset then we can use it judge our work."
- On length: "you keep coming back to length but its thing i care about the least". Do not steer by length and do not keep reporting it.

So the order of work is the judge first, tested against the readers' votes, and then a writer, judged by it. The judge was given its sealed test on 2026-11-26 and he wants it made better still, so work on the judge goes on. The writer comes after.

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

## What is here

- **The prompts.** `stories/` has one folder for each prompt the user picked: `prompt.md`, and any images that came with it in `art/references/`. In `prompt.md`, plain text is the user's own words and a blockquote is what they were replying to. Dated lines underneath are things they said later, some of them about stories that are no longer here.
- **The dataset of prompts.** `dataset/` has 5,122 prompts from r/WritingPrompts, each with every story written to it, ranked by readers' votes. `dataset/README.md` says how it is laid out and where it came from. Those stories are other people's writing.
- **The judge.** `judge/README.md` says what it is, how far it can be trusted, and how to use it. Read it before judging anything. Between two stories people wrote it agrees with the readers about four times in five, and it is right more than nine times in ten when it says it is sure. It must never be handed rules about what makes a story good. It cannot yet say how a story of ours stands against people's stories: it chooses ours every time, and nothing in the dataset can show whether readers would. Between two stories of ours it has a steady preference, and that is the instrument for the writer work: judge our stories in pairs, never one at a time, because a reader of one story gives a damaged copy the same mark as the whole story, and a reader of both catches the damage every time. A story wins a pair only if it was also not the harder of the two to follow.

There is no writer yet. Do not write stories from the user's prompts until he asks or a writer has been built.

## Rules that carry over

- **Nothing is added because it sounds right.** A change to the judge was kept only if it agreed with the readers' votes more often on tuning contests, and none of the thirteen tried did. The same holds for the writer, judged by the finished judge: a step is kept only if the stories come out better by it. The pipeline that was here before was built on argument, and it lost to one writer working alone the first time it was measured.
- **The sealed split has been used once**, for a test of the judge. No version of the judge is chosen or changed on the strength of what it showed, and sealed prompts are not used for building or tuning anything (`dataset/splits.tsv`). A later version of the judge gets its final test on prompts from a shard of the source that has never been opened.
- **Stories from the dataset are never copied** into anything we write, and are not shown to a writer unless the user decides otherwise.
- **Commit only when the user asks.**

Everything that was here before the reset is in Git history. Do not bring it back.
