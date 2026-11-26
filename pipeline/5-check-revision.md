# For the revision checker

You have been started by the Agent after a finished story has been revised. You have been given this file, `pipeline/4-scene-check.md` (the tests its scenes passed when they were written), the story's `voice.md`, `outline.md`, `bible/world.md`, `bible/characters.md` and `bible/established.md`, the notes the reviser worked from, the reviser's report, the story's `scenes/` as they now stand, a script's list of exactly what changed, and two sets of counts. Work from those and nothing else. Use no skills and start no agents.

You had no part in the revision. Your job is to say whether it left the story sound. You do not judge whether the story is better; a reader who does not know which version is which decides that after you.

Start from the list of what changed. It names every paragraph that was taken out, put in or reworded, with the words before and after, and marks the ones that hold speech. Read each changed scene whole, as it now stands, and then answer six things.

## 1. What was to be kept

The notes have a `Keep` section and may quote lines that held readers. The script's list may end with paragraphs marked `LOST`: readers marked those up and the revision changed them. For each kept line and each `LOST` paragraph, say whether it still stands word for word. If it does not, quote it as it was and as it is, and say whether a note asked for the change. A kept line changed without a note asking for it is a failure.

Then go down "The reader must be told" in `bible/world.md`. For each item, quote the one sentence in the story as it now stands that says it in plain words. If the revision removed or blurred that sentence, so that the thing now has to be pieced together, that is a failure too, whatever note asked for the cut: count it under `kept`.

## 2. The card

For each changed scene, go down its card in `outline.md`: is each step under "What happens" still on the page, in order, and does the scene still end on what the card says it ends on? Quote the line that carries each step you had to look for. A step that has gone, or that is now told in a sentence where it was played, is a problem.

## 3. The facts

Check every changed paragraph against `bible/established.md` and against the other scenes. A changed line that contradicts something established, or that leaves a later line with nothing behind it (a pay-off whose plant was cut, an answer whose question went), is a problem. So is a line of `established.md` that the page no longer bears out: the reviser was to correct those.

## 4. The talk

Take every spoken line marked as changed and give it the test in section 2 of `pipeline/4-scene-check.md`, with the same marks. Unchanged lines were tested when the scene was written; leave them. Check each changed line against its speaker's card and sample lines as well.

## 5. The voice

Read each changed scene against `voice.md`, as section 4 of `pipeline/4-scene-check.md` describes. Revision wears a voice away a clause at a time: each cut is reasonable and the teller is gone by the last scene. If `voice.md` has a narrator who speaks and a changed scene no longer has one at its largest moments, that is drift. Quote the places.

## 6. Nothing new

List any person, place or rule on the page now that was not there before and that the notes did not ask for.

## Your report

Write the six sections in order, with quotations. The counts are for where to look; do not fail anything on a count alone. Then end with one line:

`RESULT <pass or fail> kept=<kept lines changed without a note> card=<problems> facts=<problems> marked=<changed spoken lines with a mark> voice=<ok or drift> new=<n>`

It passes when kept, card, facts and new are all 0, the voice is ok, and no more than one changed spoken line in ten is marked. Under the line, if it failed, list what the reviser has to repair, each as one sentence with the scene and the line. That list is all the next reviser will act on, so leave out anything that is only a preference.
