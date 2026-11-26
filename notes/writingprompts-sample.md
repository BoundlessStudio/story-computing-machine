# What readers of prompts vote up

Sixth pass, 2026-11-25. Jamie asked for a sampling of r/WritingPrompts as a data source of prompt and highest-ranked story, to refine the pipeline with. No story of ours was written.

## The data

Reddit does not allow automated reading, and both attempts from this session were refused by the site. Nothing here came from Reddit directly. It came from two published research collections built from r/WritingPrompts:

- **euclaise/WritingPrompts_preferences** (Hugging Face, MIT licence): 265,174 prompts from 2012 to 2022, each with every response, its score and the time it was posted. One of its five parts was used, 53,035 prompts.
- **LitBench** (Stanford, 2025): 43,827 pairs of stories written to the same prompt, in every one of which the story with more votes was posted later. A random 4,000 pairs were drawn, and the 3,359 in which both were stories were measured as a second, independent check.

`research/writingprompts/build.py` makes the table. It keeps prompts tagged [WP] that scored 100 or more and drew at least three responses that are stories (150 words or more, not verse, not a moderator's notice), where one story clearly came first. That left **5,122 prompts and 43,897 stories**. Each story is measured with the pipeline's own counts and a few more. The table is `shelf/writingprompts/table.jsonl.gz`, with `index.tsv` beside it for a spreadsheet. Git ignores that folder.

The stories are other people's writing. The table holds prompts, votes and numbers, and no story text. `build.py --keep-text` will fetch the stories to the ignored folder for reading. None is in this repository and none may be handed to a writer.

## Votes are not quality, so the comparison is a hard one

Two things other than the story decide votes. The top story was posted a median of 106 minutes after the first response and the others 357: early stories are seen by more people. And 26% of top stories end by pointing at their writer's own subreddit, against 6% of the others: writers with a following start ahead.

So `research/writingprompts/compare.py` sets each top story only against stories that were posted **before** it and still got less than half its votes. There are 1,584 such prompts. It then repeats the comparison with length held still (earlier stories within a quarter of the top story's length) and with writers who have a following left out.

## What the top story does that the stories it beat do not

Differences are top story minus the earlier stories it beat. The figure in brackets is the distance from zero in standard errors; three or more is solid.

| | top stories | others | beat from behind | same length | no following | LitBench pairs |
|---|---|---|---|---|---|---|
| words per paragraph | 32 | 39 | −15 (5.9) | −19 (4.9) | −19 (3.9) | −20 (11.3) |
| words in the first paragraph | 35 | 41 | −13 (4.7) | −20 (4.6) | −20 (3.8) | −21 (10.5) |
| words in the last paragraph | 15 | 22 | −19 (7.1) | −20 (4.6) | −19 (3.6) | −21 (10.7) |
| ends on a paragraph of 12 words or fewer | 44% | 34% | +12 points (7.6) | +10 (3.5) | +11 (3.1) | |
| words per sentence | 10.7 | 11.5 | −1.0 (7.2) | −1.0 (4.5) | −1.0 (3.3) | −0.9 (8.1) |
| speaking turns | 8 | 5 | +4.9 (14.6) | +2.4 (4.7) | +2.2 (3.8) | +1.2 (6.1) |
| words | 617 | 545 | +233 (21.7) | | | −7 (1.1) |

In plain words: the story readers rank first gets to its first event sooner, breaks into shorter paragraphs, lets people talk to each other more often, and stops on a short last paragraph. All four hold when length is held still, when known writers are left out, and in the second collection.

Length is not settled. The top story is usually longer than the stories it beat (in 68% of contests), but in the LitBench pairs the later, higher-voted story is no longer than the other.

**What made no difference:** telling it as "I", present tense, opening on a line of speech, how many of the prompt's own words come back or how soon, similes, glue words, the length of speaking turns, and whether the mood at the end is lower than at the start. Nothing here says a sad ending wins or loses.

**What these stories are like:** 617 words at the median, and only 3 in 100 reach 1,500. When the prompt speaks to "you", 72% of top stories are told as "I", 25% in the third person and 3% as "you". A fifth of the words are spoken aloud.

## The third set of norms agrees with the first two

| | top-voted prompt stories | fiction of 1961 | older adventure and fantasy | the six versions of our story |
|---|---|---|---|---|
| adverbs ending in -ly, per 1,000 | 11.7 | 11.8 | 11.5 | 0.5 to 2.0 |
| glue words | 49.2% | 50.0% | 53.3% | 54% to 59% |
| words per paragraph | 32 | 45 | 54 | 31 to 47 |
| words in the first paragraph | 35 | | | 62 to 80 in the last three |

One top story in a hundred has as few adverbs as every version of ours. That makes three independent sets of human fiction against which our prose is scrubbed.

Two things written in the last pass were corrected by this one:

- **Clipped talk is not a fault by itself.** The mark added to `tools/dialogue_profile.py` fires on about one published sample in thirty, but on 27% of top-voted prompt stories, and turn length makes no difference to votes. It still marked the three versions Jamie sent back and none of the three he kept, so it stays as a note that says where to look. What he objected to was talk that could not be followed, and the scene checker tests that line by line.
- **Talk at the end is not a fault either.** A quarter of top stories end on a spoken line, slightly more than the stories they beat. The rule that a story is settled by an act now counts words as the act when saying them is the deed, and fails only a climax in which someone explains.

## Eight pairs, read blind

Counts cannot see what a story does with its prompt. So eight pairs were read without knowing which story won: the top story, and an earlier story of similar length that it beat by four to one or more. The winner was picked in all eight. Eight is a small number, and this part is a guide and not a finding. What the winners did:

1. **They start where the prompt stops.** The reader has just read the prompt. The winners open with it already true. Several of the stories they beat spent their opening acting the prompt out again or filling in history.
2. **They answer what the prompt leaves open, and the answer is a cause.** How did it come about, why, what happens next? The winner's answer came out of what the prompt's own thing was and could not have been attached to another prompt. The stories they beat took the premise as given and staged an ordinary scene around it: a fight, a confession, someone telling their history.
3. **They hold one thing back and stop on it.** Every winner ended within a line or two of its payoff. The stories they beat ended on a summing-up, an open question, or an offer to write more.
4. **They find the second feeling.** The comic prompts were won by stories that found something tender in them, and the grim ones by stories that found something absurd or vast.

The third of these is the one the counts confirm.

## What changed

- **Takes.** Each take now states the question the prompt leaves open and its answer. Two checks were added: the take starts where the prompt stops, and its answer is a cause that would fit no other prompt. The guesser lists the answer everyone would give, and takes 2 to 5 may not use it.
- **Plan.** Point 22 and test 26: the first scene does not act out the prompt again, and no step follows the payoff. Test 12 now also asks for the plan's answer. When the prompt speaks to "you", the story is told as "I" or in close third unless the user asked otherwise.
- **Scenes.** Scene writers are told to keep paragraphs short and say why.
- **Whole story.** `tools/pace.py` prints the average, first and last paragraph beside the top stories' and marks any that is longer than three in four of them.
- **Self-check.** `tools/selfcheck.py` now fails a template that asks for the same field twice. One had got into the takes in the last pass.

## What was not changed

- **Length.** These stories are a sixth the length of ours, because a Reddit comment holds about 1,700 words. Nothing here says a longer story is worse.
- **Point of view, tense, endings up or down.** No difference was found, so no rule was written.

## Limits

Votes measure what readers on one site liked on one day. The stories are short. The collection ends in 2022 and one fifth of it was used. The mood measure is a word list and is crude. The blind reading is eight pairs by one reader. No story has been through this pipeline.

## Sources

- euclaise/WritingPrompts_preferences, <https://huggingface.co/datasets/euclaise/WritingPrompts_preferences>
- LitBench training pairs, <https://huggingface.co/datasets/SAA-Lab/LitBench-Train>; the paper is arXiv 2507.00769
