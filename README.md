# Story Computing Machine

The aim is a Writer that would have produced highly ranked stories. The Judge is evaluated on Reddit winners and on human choices between model-written drafts. The Writer uses the plain reader to choose drafts and a tested revision to finish them. Changes to the Writer are evaluated blind by both readers on shared prompts.

- [stories/](stories/README.md) holds my prompts, one folder each.
- [dataset/](dataset/README.md) holds 5,122 prompts from r/WritingPrompts with every story written to each, ranked by readers' votes.
- [judge/](judge/README.md) holds the judge: what it is, how far it can be trusted, and how to use it. [judge/LOG.md](judge/LOG.md) is the record of everything tried.
- [writer/](writer/README.md) runs the active Writer and links to its paired tests, original ballots and complete drafts.

What was here before, a staged pipeline that wrote stories from prompts with its tests and notes, was removed. It is in Git history.
