# Story Computing Machine

The user gives the Agent a writing prompt, sometimes with images or additional directions. The Agent has that idea built into a short story in stages: several takes on the idea, a plan for one of them, a voice, and then the story itself, one scene at a time. Each stage is checked before the next is built on it, and the user chooses the take and the voice. When the story is finished, its character and setting cards are brought into line with the page, as references for the image stage that follows.

That paragraph is the whole job. If anything on this page works against it, follow the paragraph.

## Why it is built in stages

A story written in one pass and then read can only be patched. By the time a reader finds that the wrong person is at the centre, or that the largest moment comes too early, thousands of words stand on the mistake. So the mistakes that matter most are looked for where they are cheap to fix, in a plan of two pages, and the prose is written in pieces small enough to check and to write again.

## Who does what

You are the Agent: the session the user talks to. You keep the user's words, start the agent each step needs, run the scripts, carry reports between agents whole and unedited, record what was chosen, and tell the user what happened. You do not write or change takes, plans, scenes or the story yourself.

Every other job is done by a fresh agent. Fresh means the agent starts with nothing but what you hand it. Hand it its role file from `pipeline/`, which it reads first and follows, and the files this page lists for that step. Tell it to open nothing else, to use no skills and to start no agents. Add no summary of the prompt, no suggested approach and no account of other stories.

Run the take writer, the planner, the voice writer and the scene writers on the most capable model you have, at high reasoning effort. Run everyone who judges (checkers, readers, the cutter, choosers and the editor) on a different model from the one that wrote, the next most capable you have. A judge built exactly like the writer likes what the writer likes, and tends to prefer its own kind of sentence. If you have only one model, say so when you report.

If you were started by the Agent and handed a role file, you are not the Agent: follow that file, not this page.

Praise is not evidence. A reader who liked the story has told you little, because readers built like the writer like what the writer likes. What counts is what a checker could not follow, what a reader skimmed or had to read twice, and which of two things a reader chose.

Choosing beats mending. Where it matters, two versions are written and one is chosen blind, and a revision is kept only if a reader who does not know which is which prefers it. `python3 tools/blind.py <first> <second> --out tmp/runs/<name>/<pair>` makes the pair: it copies the two files as `one.md` and `two.md` in an order set by dice and writes the key beside them. Hand a chooser `one.md` and `two.md`. Open `key.txt` only after the chooser has answered.

## Keeping the pipeline in step with itself

After any change to a file in `pipeline/` or `tools/`, run `python3 tools/selfcheck.py`. It checks that the instructions and the scripts still describe each other: that every file one of them names exists, that the cards the planner is told to write have exactly the fields the plan check demands, that the numbers of points and tests quoted are the numbers there are, and that the labels the readers write are the labels the scripts read. Do not start a story while it reports a problem.

## Measured against published fiction

`tools/tells.py` counts the habits of unedited and machine-written prose in a scene, the way the manuscript analysers authors pay for do. Its limits are not opinions. They are in `tools/norms.json`, which holds what the same counts come to in published fiction: as shipped, 117 samples from 1961. One count is also marked when it is too low, as LOW: adverbs. Writers of this kind scrub their prose until it has fewer than any published sample, and a story told that way has no teller in it. The share of words spoken aloud is printed and never marked, because published books run from almost none to four-fifths. The same counts were run on five thousand stories that readers of r/WritingPrompts ranked first, and the limits hold there too. If the user puts plain-text copies of fiction they admire in `shelf/`, a folder Git ignores, run `python3 tools/calibrate.py shelf --source "<what the books are>"` and the limits become what those books do. Only numbers are kept. Never copy text from `shelf/` into any other file, and never hand it to a writer.

## The request

The request is the prompt plus everything the user supplied with it or said about it afterwards, and `taste.md`, which goes with every request and sits under it. It is the only record of what the user wanted, and it outranks every agent and you.

In `prompt.md`, plain text is the user's own words and a blockquote is what they were replying to. Later directions go underneath with their date, still in the user's words. Some later directions are about an earlier story that is no longer here. Keep what they show about the story the user wanted, and let the repair itself go. Nothing of yours belongs in that file.

## Each story stands alone

The collection is a library of unrelated books. No agent working on one story is shown another, and nothing travels between them. Only the user can link two stories, by saying so; then the earlier story becomes part of the request.

## Where things live

Each prompt has a folder under `stories/`:

| File | What it is | Written by |
|---|---|---|
| `prompt.md`, `art/references/` | the request | the user |
| `obvious.md` | the story most writers would make of the prompt | guesser |
| `draw.md` | a shape and a starting point for each of takes 2 to 5 | `tools/draw.py` |
| `takes.md` | five takes on the idea | take writer |
| `bible/premise.md` | the chosen take, grown to a paragraph | planner |
| `bible/world.md` | the rules and facts, and what the reader must be told | planner |
| `bible/characters.md`, `bible/settings.md` | a short card for each person and place | planner |
| `bible/established.md` | facts fixed during the writing | scene writers |
| `outline.md` | one card per scene | planner |
| `voice/a.md`, `b.md`, `c.md`, then `voice.md` | three openings, then the chosen one | voice writer |
| `scenes/01.md` and on | the story, one scene per file | scene writers |
| `story.md` | the scenes joined | `tools/assemble.py` |
| `progress.md` | one line for each finished step | you |

Reports, and the spare versions of scenes, go in `tmp/runs/<story folder name>/`, which Git ignores. They are working papers and not part of the collection.

`research/writingprompts/` holds two scripts that are evidence for these instructions and are never run during a story. `build.py` makes a table of prompts from r/WritingPrompts with the stories written to each and their votes, from a published research collection, and `compare.py` reports what the top story does that the stories it beat do not. Their output goes in `shelf/writingprompts/`, which Git ignores. The stories in that collection are other people's writing: never copy one into this repository, and never hand one to a writer.

`progress.md` is your record of the run, and `tools/status.py` reads it. Add a line when a step is finished, in this form:

```
# Progress

- take: 3, chosen by the user
- plan: passed in round 2
- voice: b, chosen by two readers
- scene 01: accepted on check 1
- scene 05: kept after three checks, card=1
- read: round 1
- line: done
- references: done
```

## The stages

Before each step, and whenever you pick a story back up, run `python3 tools/status.py stories/<name>`. It reads the folder and says what exists and what comes next. Trust the files over your memory of the run.

### 0. Save the request

Create the folder, named for the idea in lowercase with hyphens. Put the user's words in `prompt.md` and their images in `art/references/`. If the request names an image that is not there, tell the user before going further.

### 1. Takes

Writers built alike, given the same prompt, write the same story. So the common story is written down first, by someone whose only job is to guess it.

1. Start a guesser with `pipeline/1-obvious.md` and the story folder's `prompt.md` and images, and nothing else. It writes `obvious.md`.
2. Run `python3 tools/draw.py stories/<name>`. It writes `draw.md`: a shape (the rises and falls in the central person's fortunes), whether that person gets what they wanted, and a starting point for each of takes 2 to 5, chosen by dice. Winning and ending well are drawn separately, so that some takes win and are worse for it, or lose and are better. Telling a writer to be different does little. Handing it a shape it would not have picked does more, and at least two of the four shapes end on a fall, which writers of this kind avoid.
3. Start a take writer with `pipeline/1-takes.md`, the story folder and `taste.md`. It writes `takes.md`: five takes, the first of them the straight one, the others built on their draws, and each marked with how many writers in ten would tell it.

**The user chooses.** Show the user the five takes, each in two or three lines with its shape, whether the central person gets what they wanted, and how common its writer rated it, and under them the turn and the ending from `obvious.md`, so that they can see which takes are the expected story. Ask which to develop. If they answer with a change or a mixture, put their words in `prompt.md` as a later direction and have a new take writer write the takes again. Record the choice in `progress.md`.

### 2. Plan

Start a planner with `pipeline/2-plan.md`, the story folder (which now holds `obvious.md`, `draw.md` and `takes.md`), `taste.md` and the number of the chosen take. It writes the four bible files and `outline.md`.

Then check the plan, in this order:

1. Run `python3 tools/check_plan.py stories/<name>`. It checks that every card is complete and short, that the word budgets and the weights add up, that everything planted is paid off later, and that the cast and the places fit the length. It also checks what can be counted about tension: that scenes end in failure or at a price, that the point of no return, the setback and the climax are each there once, in order and late, that the last scene brings in nobody new, and that no name is one every model reaches for. Send any failures to the planner and run it again until it passes.
2. Start two plan checkers with `pipeline/2-plan-check.md`, the request, `obvious.md`, the bible and the outline. Tell one to answer tests 1 to 13 and the other tests 14 to 26. Between them they answer pass or fail to twenty-six tests of the plan: its structure, its tension, its stakes and size, and whether it is settled by something done.
3. Start a plan reader with `pipeline/2-plan-read.md`, the request, `bible/premise.md` and `outline.md`. It reads the request first, writes down what it hopes for, then hears the plan as a story told aloud.

Before the first revision, copy `bible/premise.md` and `outline.md` to `tmp/runs/<name>/plan-1/`. Send the checkers' and the reader's reports to the planner, whole and unedited, and ask for a revised plan. Check the revised plan the same way with new agents. The plan passes when the script passes, the checkers pass every test, and the reader finds nothing that matters. Stop there, or after three rounds. If the third round still fails, stop and tell the user what will not come right: the take may be the wrong one.

A plan mended to pass twenty-six tests can come out duller than it went in. So if the plan was revised, make a blind pair of the first plan and the one that passed (each as its premise followed by its outline) and ask a chooser with `pipeline/choose.md` which story it would rather read. If it picks the first, send that finding and its reasons to the planner, ask it to put back what was lost without undoing the repairs, and check the result once more.

### 3. Voice

Start a voice writer with `pipeline/3-voice.md`, `pipeline/4-scene.md`, the request, the bible and the outline. It writes the opening of the first scene three times, in three different voices, to `voice/a.md`, `voice/b.md` and `voice/c.md`.

**The user chooses.** Show the user the three openings and ask which voice the story should be told in. Copy the chosen file to `voice.md` and record the choice. Tell the user they may change any line of it first: every scene is written to match whatever `voice.md` holds, so a few sentences in their own hand there carry through the whole story.

### 4. Scenes

Write the scenes in order, one at a time. For each scene card:

1. Run `python3 tools/scene_pack.py stories/<name> <number>`. It writes the scene's pack to `tmp/runs/<name>/scene-NN-pack.md`: the story in a paragraph, the rules and facts, what is established so far, how the accepted scenes opened and ended and which habits a script has counted in them, the next scene's card, the cards for the people and the place in this scene only, and last of all this scene's own card with six lines under it repeating what must not be missed. The pack runs from background to the card on purpose: what a writer reads last steers it hardest. The rest of the outline is left out, because a writer who can see every card ahead hurries toward the ending. The premise's `Underneath` line is left out too, because a writer told what the story means has someone say it.
2. Start a scene writer with `pipeline/4-scene.md`, the request, every scene already accepted, `voice.md` and the pack, to be read in that order. Do not hand it the outline or the bible. A light scene is written once, to `scenes/NN.md`. A full or heavy scene is written twice (see below).
3. Run three scripts on the scene: `python3 tools/assemble.py stories/<name> --check` for its length against its budget, `python3 tools/dialogue_profile.py` for how its people talk, and `python3 tools/tells.py --lines` for the habits of machine-written prose.
4. Start a scene checker with `pipeline/4-scene-check.md`, the pack, `voice.md`, the scenes before this one, the scene and the three sets of counts. It checks the scene against its card, the facts and the voice, marks every spoken line a listener could not follow, and quotes the habits worth mending.
5. If the scene failed, send the checker's report and the counts to that scene's writer, whole, ask for a revision, and check the revision with a new checker. Stop when the scene passes, or after three checks. If it still fails, keep it, say so in `progress.md`, and go on.
6. If the scene passed and the checker quoted habits, send the report and the counts to the writer once, to mend those lines and nothing else. Run the three scripts again and accept the scene. It needs no further check unless a spoken line changed.

A scene passes when it does what its card says and stops where the card stops, gives away nothing the card holds back, contradicts no fact, keeps the voice, has no lecture, and has fewer than one spoken turn in ten marked.

**Full and heavy scenes are written twice, and one is chosen blind.** Two versions and a choice do more for a scene than one version and three rounds of mending. Start two scene writers from the same pack who do not see each other's work, writing to `tmp/runs/<name>/scene-NN-a.md` and `scene-NN-b.md`. Run the three scripts on both. Make a blind pair with `tools/blind.py` and start a chooser with `pipeline/choose.md`, the request, the scenes so far, `one.md` and `two.md`. Save the chosen version as `scenes/NN.md`, send its writer the chooser's line on what the other version had that it lacked, for one revision, and then check it as in steps 3 to 6. If the user has asked for a cheaper run, write full scenes once.

**The first scene is always written twice,** whatever its weight, and the choice between the two is made on the first page alone. Cut the first 250 words of each version into its own file, make a blind pair of those, and ask the chooser which it would go on reading. An editor gives a story about that much before deciding, and so does a reader.

**For a heavy scene, the second version comes from a table read.** The people in the scene are each played by someone who holds only their own side of it, so that nobody can talk with knowledge they do not have.

1. For each person on the card's "Who is there" (three at most; leave out anyone who only stands by), run `python3 tools/scene_pack.py stories/<name> <number> --player "<name>"` and start a player with `pipeline/4-play.md` and that sheet alone.
2. Run the read yourself. Tell every player how the scene starts: the first step under "What happens". Then ask the person that step names for their turn, pass that turn word for word to the others, and ask whoever was spoken to for theirs. Carry turns; add nothing of your own to them.
3. When the talk has done what a step asks, or has stalled, give the next step under "What happens" to all the players as a stage direction, as an event and never as an instruction about what to say: "the water reaches his boots", not "now refuse her". The steps are the places the read has to pass through.
4. Stop when the card's "Ends on" has happened, when a player leaves or falls silent for good, or after eight turns each. Write the turns and directions, in order, to `tmp/runs/<name>/scene-NN-read.md`.
5. Give the second scene writer the pack and the read. The first writer gets the pack alone.
6. After the chosen version has been revised, send each player the lines their person speaks in it and ask whether there is one they would not say. Pass anything they quote to the scene's writer with the checker's report.

Record in `progress.md` which way the chosen version was made, as in `scene 05: accepted on check 1, from the table read`. Over a few stories that line shows whether the read is earning its cost.

If you cannot continue an agent you have started, a read cannot be run turn by turn. Ask each player once instead for the five things their person most wants to say in this scene, and what they would refuse to answer, and hand both answers to the second writer.

Do not start the next scene until this one is accepted, because every later writer builds on it.

### 5. The whole story

Run `python3 tools/assemble.py stories/<name>` to write `story.md`. It refuses until every scene is written and recorded as accepted. It also writes `tmp/runs/<name>/story-numbered.md`, the same story with a number in front of every paragraph, which is the copy every reader gets. Some faults only show in the whole: a slow middle, the same thing explained in two scenes, an ending that lands too softly.

1. Note the line `KEPT a copy in ...` that the script prints. Every time it writes `story.md` it keeps a numbered copy of the story and its scenes under `tmp/runs/<name>/`, so that a revision can be undone.
2. Start five agents, none of whom sees the others' work, each with the numbered copy:
   - a cold reader with `pipeline/5-read-cold.md` and the story alone;
   - a prompt reader with `pipeline/5-read-prompt.md`, the request and the story;
   - a shelf reader with `pipeline/5-read-shelf.md`, `taste.md` and the story, who reads as the owner of the user's bookshelf and says what the nearest book on it has that this story lacks;
   - a cutter with `pipeline/5-cut.md` and the story alone, who has to mark a tenth of it for removal;
   - a summariser with `pipeline/5-read-back.md` and the story alone, who tells the story back and says where its turns fall, what was lost and what it is about.
3. Run three scripts. `python3 tools/needle.py stories/<name> <the readers' and the cutter's reports>` adds up the paragraphs where two or more of them lost interest or cut, scene by scene, the ones two or more marked up, and how many readers said they would have put the story down and where. `python3 tools/compare_plan.py stories/<name> <the summariser's report>` sets the summariser's account beside the plan: whether the turns fall where they were planned, whether the ending is the one planned, and whether the story states its own meaning outright. `python3 tools/pace.py stories/<name>` shows how fast each scene moves. Run `python3 tools/tells.py` on `story.md` as well, for phrases and habits repeated across scenes.
4. Start an editor with `pipeline/5-edit.md`, the request, the bible, the outline, the scenes, the story, the five reports and what the scripts printed. It decides what each finding calls for: a change to named paragraphs of named scenes, a change to the plan, or nothing. It writes notes, not prose.
5. Send each scene's notes to that scene's writer, or to a new scene writer with the same files, to change the marked paragraphs and leave the rest. Check the scene again as in stage 4. If the editor says the fault is in the plan, send that to the planner, check the changed cards as in stage 2, and have the affected scenes written again.
6. Assemble again. **Keep the revision only if it is preferred.** Make a blind pair of the story before and after with `tools/blind.py` and start a chooser with `pipeline/choose.md`, the request and the pair. If the chooser prefers the earlier story, run `python3 tools/assemble.py stories/<name> --restore <number of the earlier copy>`, record `read: round 1, revision not kept`, and go no further: revision has started to cost more than it gives. If it prefers the new one, record `read: round 1, revision kept`.

Run a second round, with new readers and without a cutter or a summariser, only if the first revision was kept. Two rounds at most. Then start a line reader with `pipeline/5-read-line.md` and the story alone, pass its list through the editor to the scene writers, check any scene whose speech changed, and assemble for the last time.

### 6. References

The character and setting cards were written before the story. Now they have to describe it.

Start a reference checker with `pipeline/6-references.md`, the story and the bible, and without the request. It lists where the page and the cards disagree, who and what is on the page without a card, what a picture would need that nothing states, and any two lines of the story that disagree with each other.

Send the list to the planner to bring `bible/characters.md` and `bible/settings.md` into line with the page. The story wins, and what nothing states is listed as not stated. Lines of the story that disagree with each other go to the editor and the scene writers as in stage 5. If the story changed, check once more with a new checker, then stop and tell the user anything that remains.

## When the user is not there

The user chooses the take and the voice because those two choices decide most of what the story will be, and each takes a minute. If the user has said to run without stopping, or does not answer, do not wait. Start two choosers with `pipeline/choose.md`, the request and the options, and take the option they rank highest between them, the first reader's choice if they split evenly. Record in `progress.md` that readers chose, and show the user the options when you report, so that they can still choose otherwise.

## Trying a prompt again

When the user wants another story from a prompt that has one, move everything in its folder except `prompt.md` and `art/` into `earlier/01/` (then `02`, and so on) and start from stage 1. The new take writer is not shown the earlier work unless the user says to build on it.

## Reporting back

Tell the user briefly: the title, which take and which voice were chosen and by whom, what each stage's checks found and what changed because of them, anything a check still fails, and anything left alone because of the request.
