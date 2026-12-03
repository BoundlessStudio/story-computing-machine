# Story Computing Machine

The aim is a Writer that would have produced highly ranked stories. The Writer uses the plain reader to choose among drafts and causal repair to finish the chosen story. The seven-question reader describes changes in the stories. Human votes on model-written fiction are the final test of both readers. The commands and tests require Python 3.11 or later.

To start the Writer in this project's chat, send a message like `[WP] At closing time, someone comes to the lost-and-found to claim a Tuesday.` The reply links to the finished story. [Start a story from the terminal or a prompt file](writer/README.md#start-a-story)

- [stories/](stories/README.md) holds the manuscripts and prompts. The [reading index](stories/INDEX.md) covers the original collection of 340 archive prompts and 662 selected dataset prompts, plus stories added since. [Read the 1,000 December stories](stories/PROMPTS-2026-12-02.md)
- [dataset/](dataset/README.md) holds 5,122 prompts from r/WritingPrompts with every story written to each, ranked by readers' votes.
- [judge/](judge/README.md) holds the judge: what it is, how far it can be trusted, and how to use it. [judge/LOG.md](judge/LOG.md) is the record of everything tried.
- [writer/](writer/README.md) runs the active Writer and links to its paired tests, original ballots and complete drafts.

What was here before, a staged pipeline that wrote stories from prompts with its tests and notes, was removed. It is in Git history.
