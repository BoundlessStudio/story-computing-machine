# Story Computing Machine

Started over on 26 November 2026, from the prompts and the dataset. The aim is a writer that would have produced highly ranked stories. The first thing built is a judge, tested against the readers' votes: between two stories people wrote it agrees with them about four times in five. Between two stories of ours it has a steady preference, which is how the writer will be steered; whether that preference is a reader's is the open question (`judge/README.md`, "Where it goes wrong").

- [stories/](stories/README.md) holds my prompts, one folder each.
- [dataset/](dataset/README.md) holds 5,122 prompts from r/WritingPrompts with every story written to each, ranked by readers' votes.
- [judge/](judge/README.md) holds the judge: what it is, how far it can be trusted, and how to use it. [judge/LOG.md](judge/LOG.md) is the record of everything tried.

What was here before, a staged pipeline that wrote stories from prompts with its tests and notes, was removed. It is in Git history.
