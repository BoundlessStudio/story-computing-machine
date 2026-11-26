# Story Computing Machine

The user gives the Agent a writing prompt, sometimes with images or additional directions. The Agent has that idea built into a short story in stages: several takes on the idea, a plan for one of them, a voice, and then the story itself, one scene at a time. Each stage is checked before the next is built on it. The take and the voice are chosen for the user, from their taste and the prompt, and shown to them afterwards. When the story is finished, its character and setting cards are brought into line with the page, as references for the image stage that follows.

That paragraph is the whole job. If anything on this page works against it, follow the paragraph.

## Why it is built in stages

A story written in one pass and then read can only be patched. By the time a reader finds that the wrong person is at the centre, or that the largest moment comes too early, thousands of words stand on the mistake. So the mistakes that matter most are looked for where they are cheap to fix, in a plan of two pages, and the prose is written in pieces small enough to check and to write again.

## Who does what

You are the Agent: the session the user talks to. You keep the user's words, start the agent each step needs, run the scripts, carry reports between agents whole and unedited, record what was chosen, and tell the user what happened. You do not write or change takes, plans, scenes or the story yourself.

Every other job is done by a fresh agent. Fresh means the agent starts with nothing but what you hand it. Hand it its role file from `pipeline/`, which it reads first and follows, and the files this page lists for that step. Tell it to open nothing else, to use no skills and to start no agents. Add no summary of the prompt, no suggested approach and no account of other stories.

**Start a new agent for every step. Do not continue one.** A second message to an agent sends it everything it has already read and written, so a writer on its fourth round of notes costs twice what a new one with the same files does, and a planner on its third revision three times. A new agent with the right files does the step as well: on the first run new writers put back lines, mended a voice and repaired a marked turn, and each passed its check. So a scene is mended by a new scene writer, a plan is revised by a new planner, and a finished story is revised by one new reviser. The single exception is a player in a full table read, who has to be carried turn by turn. Because nothing is continued, nothing is typed: every message you send is a hand-off printed by a script.

Do not type a hand-off from memory, and add nothing to one. Run `python3 tools/handoff.py stories/<name> <role>` (with the scene number, `--version`, `--check`, `--half`, `--who`, `--pair`, `--take` or `--notes <report>` where the role needs one; `--roles` lists the roles) and give the agent what it prints, whole. It prints the role file, every file that role is allowed, in the order this page gives them, where to write, and the kind of model to run it on. A file the role needs that does not exist yet is marked MISSING, and the hand-off waits until it does. On this pipeline's first run three scene writers were started by hand without the request, and the one who was given it late changed two lines of speech because of it. Twice on that run a sentence of the Agent's own was added to a message ("do not make the scene longer"), and the story lost its best joke to pay for a line.

**Start each agent as the slim type its hand-off names.** `agents/` defines four: `scm-player` can only read, `scm-judge` can read and write a report, `scm-writer` can also edit, and `scm-planner` can also run the plan check. A general-purpose agent carries the definition of every tool the session has, used or not. Measured in the session that made the first run, that was about 77,000 tokens before the agent had read a file, against about 19,000 for a type with two tools, and a run starts more than a hundred agents: most of the first run's seventeen million tokens were tool definitions no agent used. Agent types are read from `.claude/agents/` when a session starts, and an agent working through a remote link may not write there, so the user copies them in once (`agents/README.md` has the two commands). If the session does not list the four `scm-` types, use a general-purpose agent, and tell the user in your report that the run was made the expensive way and what would change that.

Run the take writer, the planner, the voice writer, the scene writers and the reviser on the most capable model you have, at high reasoning effort. Run everyone who judges (checkers, readers, the cutter, choosers and the editor) on a different model from the one that wrote, the next most capable you have. A judge built exactly like the writer likes what the writer likes, and tends to prefer its own kind of sentence. If you have only one model, say so when you report.

If you were started by the Agent and handed a role file, you are not the Agent: follow that file, not this page.

**Can it be followed comes first.** The first story this pipeline finished was read by six machine readers, none of whom would have put it down, and then by the user, who said it was "confusing" and that he "didn't really follow". It never said in plain words what its chair was for, what was under the floor or what anyone stood to lose. Every agent had worked those out from hints, because agents built like the writer work things out faster than a person reading for pleasure will, and most of them held the plan as well. So the reader is assumed to have the page and nothing else: not the prompt, not the take, not the plan. How the world works, what the danger is, what must be chosen and what it costs are said outright, early, in plain words. Every stage has a test for it, and at stage 5 one reader is made to stop after each part of the story and answer before reading on, which is the nearest thing here to a person reading once. When being clear and being subtle pull apart, the pipeline takes clear.

Praise is not evidence. A reader who liked the story has told you little, because readers built like the writer like what the writer likes. What counts is what a checker could not follow, what a reader skimmed or had to read twice, and which of two things a reader chose.

Choosing beats mending. Where it matters, two versions are written and one is chosen blind, and a revision is kept only if a reader who does not know which is which prefers it. `python3 tools/blind.py <first> <second> --out tmp/runs/<name>/<pair>` makes the pair: it copies the two files as `one.md` and `two.md` in an order set by dice and writes the key beside them. Hand a chooser `one.md` and `two.md`. Open `key.txt` only after the chooser has answered.

## Keeping the pipeline in step with itself

After any change to a file in `pipeline/` or `tools/`, run `python3 tools/selfcheck.py`. It checks that the instructions and the scripts still describe each other: that every file one of them names exists, that the cards the planner is told to write have exactly the fields the plan check demands, that the numbers of points and tests quoted are the numbers there are, and that the labels the readers write are the labels the scripts read. Do not start a story while it reports a problem.

## Measured against published fiction

`tools/tells.py` counts the habits of unedited and machine-written prose in a scene, the way the manuscript analysers authors pay for do. Its limits are not opinions. They are in `tools/norms.json`, which holds what the same counts come to in published fiction: as shipped, 117 samples from 1961. One count is also marked when it is too low, as LOW: adverbs. Writers of this kind scrub their prose until it has fewer than any published sample, and a story told that way has no teller in it. The share of words spoken aloud is printed and never marked, because published books run from almost none to four-fifths. The same counts were run on five thousand stories that readers of r/WritingPrompts ranked first, and the limits hold there too. If the user puts plain-text copies of fiction they admire in `shelf/`, a folder Git ignores, run `python3 tools/calibrate.py shelf --source "<what the books are>"` and the limits become what those books do. Only numbers are kept. Never copy text from `shelf/` into any other file, and never hand it to a writer.

## Testing the pipeline

The pipeline is judged against the stories readers of r/WritingPrompts voted up, with `research/writingprompts/bench.py`, and not by whether its own readers liked what it made. The user asked for this on 2026-11-26: "you should be judging the pipeline against the existing data source of Writing Prompt; that the best way to test if the pipeline is working". Its own readers had passed a story he could not follow.

The collection holds prompts, every story written to each, its votes and when it was posted. That gives three tests, and a fourth that is the one that counts.

1. **Are the judges any good?** The pipeline's chooser is handed blind pairs of human stories on one prompt: the top-voted story, and a story of about the same length posted before it that got a quarter of its votes or fewer. It should choose the one the readers chose. On the first set it did in 25 pairs of 30. If a change to `pipeline/choose.md` or `taste.md` drops that, the change is wrong.
2. **Does the reader who stops mean anything?** It is run on top-voted stories, and its counts on them are the limits in `tools/follow_norms.json`.
3. **The floor.** For each drawn prompt one writer writes a story in one pass from the prompt and `taste.md`, with no plan, no check and no revision. On the first set the judges preferred that story to the top-voted one on six prompts of six. So beating the top-voted story proves nothing: a model judging a model's prose against a person's leans to the model, and the floor already clears that bar.
4. **Does the pipeline beat the floor?** The pipeline's story and the one-writer story for the same prompt are set side by side, blind, in front of five judges. Both are machine-written, so the judges' lean cancels. This is the test of whether the pipeline is working. On the first prompt it lost, five to none.

A story folder made for this test is named `stories/bench-<idea>`, which Git ignores: its prompt is somebody else's and it is not part of the user's collection. Its `prompt.md` holds the prompt and nothing else. The top-voted story for that prompt stays in `tmp/bench-held/` and no agent of the run is ever pointed there.

**Do not add a stage, a check or a rule to this pipeline because it sounds right. Add it when a story made with it beats a story made without it, blind, on prompts drawn from the collection.** Everything built before 2026-11-26 was added on argument and on what other tools do, and the first time the result was set beside one writer working alone, it lost. `notes/benchmark-1.md` has the figures.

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
| `bible/established.md` | facts fixed during the writing | scene writers, then the reviser |
| `outline.md` | one card per scene | planner |
| `voice/a.md`, `b.md`, `c.md`, then `voice.md` | three openings, then the chosen one | voice writer |
| `scenes/01.md` and on | the story, one scene per file | scene writers |
| `story.md` | the scenes joined | `tools/assemble.py` |
| `progress.md` | one line for each finished step | you |

Reports, and the spare versions of scenes, go in `tmp/runs/<story folder name>/`, which Git ignores. They are working papers and not part of the collection.

`research/writingprompts/` holds three scripts that are evidence for these instructions and are never run during a story. `build.py` makes a table of prompts from r/WritingPrompts with the stories written to each and their votes, from a published research collection, and `compare.py` reports what the top story does that the stories it beat do not. Their output goes in `shelf/writingprompts/`, which Git ignores. `bench.py` is the test of the pipeline itself (see "Testing the pipeline"); it works under `tmp/bench/` and `tmp/bench-held/`. The stories in that collection are other people's writing: never copy one into this repository, and never hand one to a writer.

`progress.md` is your record of the run, and `tools/status.py` reads it. Add a line when a step is finished, in this form:

```
# Progress

- take: 3, chosen by two readers
- plan: passed in round 2, after a mend check
- voice: b, chosen by two readers
- follow: clear on pass 1
- scene 01: accepted on check 1
- scene 02: accepted on check 2, from the short read
- scene 04: accepted on check 1, from the table read
- scene 05: kept after three checks, card=1
- read: round 1
- line: kept
- references: done
```

## The stages

Before each step, and whenever you pick a story back up, run `python3 tools/status.py stories/<name>`. It reads the folder and says what exists and what comes next. Trust the files over your memory of the run.

### 0. Save the request

Create the folder, named for the idea in lowercase with hyphens. Put the user's words in `prompt.md` and their images in `art/references/`. If the request names an image that is not there, tell the user before going further.

### 1. Takes

Writers built alike, given the same prompt, write the same story. So the common story is written down first, by someone whose only job is to guess it.

1. Start a guesser with `pipeline/1-obvious.md` and the story folder's `prompt.md` and images, and nothing else. It writes `obvious.md`.
2. Run `python3 tools/draw.py stories/<name>`. It writes `draw.md`, which holds the length to aim for and a shape (the rises and falls in the central person's fortunes), whether that person gets what they wanted, and a starting point for each of takes 2 to 5, chosen by dice. Winning and ending well are drawn separately, so that some takes win and are worse for it, or lose and are better. Telling a writer to be different does little. Handing it a shape it would not have picked does more, and at least two of the four shapes end on a fall, which writers of this kind avoid.
3. Start a take writer with `pipeline/1-takes.md`, the story folder and `taste.md`. It writes `takes.md`: five takes, the first of them the straight one, the others built on their draws, each marked with how many writers in ten would tell it, how long it would run, and its situation in two plain sentences. A take that cannot be said in two plain sentences is too complicated for a short story.

**The take is chosen from the user's taste. Do not stop to ask.** `taste.md` is there so that the user does not have to choose: it holds their own words, what the books on their shelf do, and what the prompts they collect have in them. Start two choosers with `pipeline/choose.md`, the request (`prompt.md`, any images and `taste.md`), `obvious.md` and `takes.md`. Take the take they rank highest between them, and the first chooser's if they split evenly. Record it in `progress.md` as `take: 3, chosen by two readers`, and keep both choosers' reasons for your report.

### 2. Plan

Start a planner with `pipeline/2-plan.md`, the story folder (which now holds `obvious.md`, `draw.md` and `takes.md`), `taste.md` and the number of the chosen take. `draw.md` also carries the length to aim for when the user gave none. It comes from the stories readers of prompts rank first, in `tools/prompt_norms.json`, and it is an aim: no script and no checker fails a plan or a scene for being long. What does fail is a plan that says a length its own steps cannot be played in. A step played out takes about 170 words, measured on this pipeline's first run, where a plan of 23 steps said 1,990 words and was written at 3,854. `tools/check_plan.py` fails such a plan and tells the planner to cut steps or state the true length; either answer is right. When the plan passes, tell the user in your report how long it says the story will be, beside the aim, and what the planner said a reader would lose at the aim. It writes the four bible files and `outline.md`.

Then check the plan, in this order:

1. Run `python3 tools/check_plan.py stories/<name>`. The planner is told to run it too and not to hand back a plan it fails, so this run confirms. It checks that every card is complete and short, that the word budgets and the weights add up, that everything planted is paid off later, and that the cast and the places fit the length. It also checks what can be counted about tension: that scenes end in failure or at a price, that the point of no return, the setback and the climax are each there once, in order and late, that the last scene brings in nobody new, and that no name is one every model reaches for. If it fails all the same, start a new planner (the `planner-revise` role) with the script's output saved to a file as its notes, and run it again.
2. Start two plan checkers with `pipeline/2-plan-check.md`, the request, `obvious.md`, the bible and the outline. Tell one to answer tests 1 to 14 and the other tests 15 to 28. Between them they answer pass or fail to twenty-eight tests of the plan: its structure, its tension, its stakes and size, whether it is settled by something done, and whether a reader who has only the page is told what they need, in plain words and in time.
3. Start a plan reader with `pipeline/2-plan-read.md`, the request, `bible/premise.md` and `outline.md`. It reads the request first, writes down what it hopes for, then hears the plan as a story told aloud.

Before the first revision, copy `bible/premise.md` and `outline.md` to `tmp/runs/<name>/plan-1/`. Start a new planner to revise the plan (the `planner-revise` role, with the checkers' and the reader's reports as `--notes`). Check the revised plan the same way with new agents, once. The plan passes when the script passes, the checkers pass every test, and the reader finds nothing that matters.

Two full rounds at most. New checkers always find something new, so full rounds do not close: on this pipeline's first run the failures went 13, then 7, then 5, and each round cost more than writing the story. After the second round, start another new planner for a last revision, with the second round's reports as its notes, and save its reply to `tmp/runs/<name>/planner-reply-3.md`. Then start one mend checker (the `plan-mend` role, with the second round's reports and that reply as `--notes`). It does not run the tests again. For each fault those reports named it says whether the fault is mended. The plan passes when the script passes and every named fault is mended. If one is not, start one more planner with the mend checker's report and one more mend checker, once. If it will still not come right, stop and tell the user what it is: the take may be the wrong one.

A plan mended to pass twenty-eight tests can come out duller than it went in. So if the plan was revised, make a blind pair of the first plan and the one that passed (each as its premise followed by its outline) and ask a chooser (the `choose-plan` role) which story it would rather read. If it picks the first, start a new planner with the chooser's answer as its notes, to put back what was lost without undoing the repairs, and ask a mend checker once more.

### 3. Voice

Start a voice writer with `pipeline/3-voice.md`, `pipeline/4-scene.md`, the request, the bible and the outline. It writes the opening of the first scene three times, in three different voices, to `voice/a.md`, `voice/b.md` and `voice/c.md`.

**The voice is chosen from the prompt and the user's taste. Do not stop to ask.** Start two choosers with `pipeline/choose.md`, the request, `bible/premise.md` and the three openings. Take the one they rank highest between them, and the first chooser's if they split evenly. Copy the chosen file to `voice.md` and record the choice as `voice: b, chosen by two readers`. Every scene is written to match whatever `voice.md` holds.

### 4. Scenes

Write the scenes in order, one at a time. For each scene card:

1. Run `python3 tools/scene_pack.py stories/<name> <number>`. It writes the scene's pack to `tmp/runs/<name>/scene-NN-pack.md`: the story in a paragraph, the rules and facts, what is established so far, how the accepted scenes opened and ended and which habits a script has counted in them, the next scene's card, the cards for the people and the place in this scene only, and last of all this scene's own card with six lines under it repeating what must not be missed. The pack runs from background to the card on purpose: what a writer reads last steers it hardest. The rest of the outline is left out, because a writer who can see every card ahead hurries toward the ending. The premise's `Underneath` line is left out too, because a writer told what the story means has someone say it.
2. Start a scene writer with `pipeline/4-scene.md`, the request, every scene already accepted, `voice.md` and the pack, to be read in that order. Do not hand it the outline or the bible. A light scene is written once, to `scenes/NN.md`. A full or heavy scene is written twice (see below).
3. Run three scripts on the scene: `python3 tools/assemble.py stories/<name> --check` for its length against its budget, `python3 tools/dialogue_profile.py` for how its people talk, and `python3 tools/tells.py --lines` for the habits of machine-written prose.
4. Start a scene checker with `pipeline/4-scene-check.md`, the pack, `voice.md`, the scenes before this one, the scene and the three sets of counts. It checks the scene against its card, the facts and the voice, marks every spoken line a listener could not follow, and quotes the habits worth mending.
5. If the scene failed, start a new scene writer to mend it (the `scene-mend` role, with the checker's report as `--notes`), run the three scripts again, and check the result with a new checker. Stop when the scene passes, or after three checks. If it still fails, keep it, say so in `progress.md`, and go on.
6. If the scene passed, accept it, even if the checker quoted habits. A mend for habits alone costs a whole writer, and the line reader at stage 5 reads every sentence of the story again with all the scenes in front of it.

A scene passes when it does what its card says and stops where the card stops, gives away nothing the card holds back, contradicts no fact, keeps the voice, has no lecture, and has fewer than one spoken turn in ten marked.

**Full and heavy scenes are written twice, and one is chosen blind.** Two versions and a choice do more for a scene than one version and three rounds of mending. Start two scene writers from the same pack who do not see each other's work, writing to `tmp/runs/<name>/scene-NN-a.md` and `scene-NN-b.md`. Run the three scripts on both. Make a blind pair with `tools/blind.py` and start a chooser with `pipeline/choose.md`, the request, the scenes so far, `one.md` and `two.md`. Save the chosen version as `scenes/NN.md`, and add the lines its writer set beside it (`scene-NN-a-established.md` or `-b-`) to the end of `bible/established.md`; the other version's lines are dropped with it. Then start one new scene writer to mend the chosen version (the `scene-mend` role). Its notes are the chooser's answer, which says what the other version had that this one lacks, and, after a full table read, the players' answers about their own lines (below): one mend takes both. Then check the scene as in steps 3 to 6. If the user has asked for a cheaper run, write full scenes once.

**The first scene is always written twice,** whatever its weight, because every later scene is built on it. It is chosen whole, like any other. Its first page is not chosen here: both writers open with `voice.md`, and that page was chosen at stage 3, by readers asked which opening they would go on reading.

**For a heavy scene, the second version comes from the people in it.** Each person in the scene is played by someone who holds only their own side of it, so that nobody can talk with knowledge they do not have. There are two ways to do this. The full one is kept for the scene the story turns on.

**The short read: every heavy scene but the climax.** For each person on the card's "Who is there" (three at most; leave out anyone who only stands by), run `python3 tools/scene_pack.py stories/<name> <number> --player "<name>"` and start a player with `pipeline/4-play.md` and that sheet alone (the `player-short` role). There are no turns. Each player answers once, with what their person most wants to say, what they would refuse to say, and the one thing they would ask. Write the three answers, whole and under each person's name, to `tmp/runs/<name>/scene-NN-read.md`, and give the second scene writer the pack and that file. The first writer gets the pack alone.

**The full read: the scene whose card says `Turn: climax`.**

1. Make the sheets as above and start a player with `pipeline/4-play.md` and that sheet alone (the `player` role) for each.
2. Run the read yourself. Tell every player how the scene starts: the first step under "What happens", and who is in the room at that moment. A player's sheet lists everyone on the card, and a player who is not told otherwise will speak to someone who has not come in yet. Bring a later arrival in with the step that brings them, and tell that player then what their person has seen on the way. Then ask the person that step names for their turn, pass that turn word for word to the others, and ask whoever was spoken to for theirs. Carry turns; add nothing of your own to them. These turns are the only messages in a run that you write yourself.
3. When the talk has done what a step asks, or has stalled, give the next step under "What happens" to all the players as a stage direction, as an event and never as an instruction about what to say: "the water reaches his boots", not "now refuse her". The steps are the places the read has to pass through.
4. Stop when the card's "Ends on" has happened, when a player leaves or falls silent for good, or after six turns each. Write the turns and directions, in order, to `tmp/runs/<name>/scene-NN-read.md`. If the read stopped short of the card's last step, end the file with one line in brackets saying where it stopped and what the people did instead. Do not push the players to the step: a read that parts from the card is telling the writer that the people need a reason they have not been given.
5. Give the second scene writer the pack and the read. The first writer gets the pack alone.
6. When a version has been chosen, give each player that version (the read is over, so there is nothing left to keep from them) and ask whether there is a line their person speaks in it that they would not say. Give them the whole scene and not the spoken lines cut out of it: a line tagged only "she said" cannot be told apart once its paragraph is gone. Write their answers, whole, to `tmp/runs/<name>/scene-NN-players-lines.md`. That file goes to the mender with the chooser's answer. The scene's card outranks a player: where the card fixes a word, the word stays.

On the first run the full read was used for three scenes and was more than half the cost of stage 4, because every turn sends a player everything said so far. Its version was chosen blind in two of the three, and lines from it ended up in all three accepted scenes; a checker also marked two of its lines, so it is a source of talk and not a test of it. That is why it stays where the story is decided and the short read does the rest. The short read has not yet been tried against it. Record in `progress.md` which way the chosen version was made, as in `scene 04: accepted on check 1, from the table read` or `scene 02: accepted on check 2, from the short read` or `from the pack alone`. Over a few stories those lines show what each is earning. If the user asks for the fullest run, read every heavy scene in full. If they ask for a cheaper one, use the short read at the climax too.

Do not start the next scene until this one is accepted, because every later writer builds on it.

### 5. The whole story

Run `python3 tools/assemble.py stories/<name>` to write `story.md`. It refuses until every scene is written and recorded as accepted. It also writes `tmp/runs/<name>/story-numbered.md`, the same story with a number in front of every paragraph, which is the copy every reader gets. Some faults only show in the whole: a slow middle, the same thing explained in two scenes, an ending that lands too softly.

1. Note the line `KEPT a copy in ...` that the script prints. Every time it writes `story.md` it keeps a numbered copy of the story and its scenes under `tmp/runs/<name>/`, so that a revision can be undone.
2. **First, can it be followed?** `tools/assemble.py` also cuts the story into parts under `tmp/runs/<name>/parts/`: the opening page, the rest of the first scene, then each later scene. Start a reader who stops with `pipeline/5-read-stops.md` and those parts alone (the `read-stops` role, `--check c1`). It reads one part at a time and writes down, before it opens the next, what has happened, how the world works with the sentence that said so, what the danger is, what it is still waiting to be told, and what it had to read twice. Its last line is `STOPS parts=.. pieced=.. never=.. late=.. twice=.. opening=..`.
   Then run `python3 tools/follow.py stories/<name> tmp/runs/<name>/read-stops-c1.md`. A count means nothing alone, so the script sets that line beside the same reader's counts on stories that were voted first on their prompt (`tools/follow_norms.json`). It ends `FOLLOW clear`, or `FOLLOW not clear:` and the measures on which this story is worse than every one of them.
   - If it prints `FOLLOW clear`, record `follow: clear on the first read` and go on.
   - Otherwise make a clarity pass before any other reader is spent on the story: an editor who holds that one report (the `editor-clear` role), one reviser with its notes, `tools/changed.py` and the counts, one revision checker, and then a new reader who stops (`--check c2`) and `tools/follow.py` on its report. Keep the pass if the script now names fewer measures. If it does not, restore the earlier copy. Two passes at most. Record `follow: clear on pass 1`, or `follow: not clear after two passes` with the script's last line, and tell the user in the report exactly what a reader still has to work out.
   The limits are measured: they are the most that any of six top-voted stories asked of the same reader (`pieced` 10, `late` 3, `twice` 13, `never` 2, one thing missing from the first page). The first gate here was a guess (opening clear, `late` and `never` 0, `pieced` 3 or fewer), and it failed five of those six, because a reader told to mark everything it had to put together marks a great deal in stories people follow without trouble. The counts are compared as totals and not per 1,000 words. Three of our own stories have a verdict from outside: the one the user could not follow (18, 4 and 27 in 3,869 words), the second run's story, which five judges of five put below a one-writer story, each saying its rules were hard to follow (8, 4 and 24 in 3,895 words), and that one-writer story (5, 0 and 2 in 1,098 words). Per 1,000 words all three sit inside the top-voted range; as totals the first two are outside it and the third inside. A reader's patience is spent over the whole story. So a story far longer than the aim will usually be marked here, and the cure for that is not a clarity pass, which on the first run added a quarter to the length: it is a shorter story with fewer rules, settled in the take and the plan. This choice is not put to a blind chooser: a chooser reads like the six readers who passed the first story.
3. Start five agents, none of whom sees the others' work, each with the numbered copy:
   - a cold reader with `pipeline/5-read-cold.md` and the story alone;
   - a prompt reader with `pipeline/5-read-prompt.md`, the request and the story;
   - a shelf reader with `pipeline/5-read-shelf.md`, `taste.md` and the story, who reads as the owner of the user's bookshelf and says what the nearest book on it has that this story lacks;
   - a cutter with `pipeline/5-cut.md` and the story alone, who has to mark a tenth of it for removal;
   - a summariser with `pipeline/5-read-back.md` and the story alone, who tells the story back and says where its turns fall, what was lost and what it is about.
4. Run three scripts. `python3 tools/needle.py stories/<name> <the readers' and the cutter's reports>` adds up the paragraphs where two or more of them lost interest or cut, scene by scene, the ones two or more marked up, and how many readers said they would have put the story down and where. `python3 tools/compare_plan.py stories/<name> <the summariser's report>` sets the summariser's account beside the plan: whether the turns fall where they were planned, whether the ending is the one planned, and whether the story states its own meaning outright. `python3 tools/pace.py stories/<name>` shows how fast each scene moves. Run `python3 tools/tells.py` on `story.md` as well, for phrases and habits repeated across scenes.
5. Start an editor with `pipeline/5-edit.md`, the request, the bible, the outline, the scenes, the story, the five reports, the newest report of a reader who stopped, and what the scripts printed. It decides what each finding calls for: a change to named paragraphs of named scenes, a change to the plan, or nothing. It writes notes, not prose.
6. Start one reviser with `pipeline/5-revise.md` (the `reviser` role, with the editor's notes as `--notes` and the round's number as `--check`). It is new, it holds every scene at once, it changes the scene files itself, and it brings `bible/established.md` into line as it goes. One reviser keeps a change in one scene in step with the others; on the first run four writers revising apart each cut the same phrase from a different scene. If the editor says the fault is in the plan, start a new planner with that note, check the changed cards as in stage 2, and have the affected scenes written again.
7. Assemble again, and note the numbers of the copy the readers read and the copy just kept. Then run two things into files the checker will read:
   - `python3 tools/changed.py stories/<name> <copy before> <copy after> --tally tmp/runs/<name>/scripts-N.txt <copy the readers read> > tmp/runs/<name>/changed-N.txt`. It lists every paragraph taken out, put in or reworded, and it marks as `LOST` any paragraph that two or more readers marked up and the revision changed.
   - `python3 tools/tells.py stories/<name>/story.md --lines` and `python3 tools/dialogue_profile.py stories/<name>/story.md`, both into `tmp/runs/<name>/counts-N.txt`.
8. Start one revision checker with `pipeline/5-check-revision.md` (the `check-revision` role, with the same notes the reviser had as `--notes`). It reads what changed and answers six things: whether anything that was to be kept was changed, including every sentence that tells the reader something they cannot follow the story without, whether each changed scene still does its card, the facts, the changed spoken lines, the voice of each changed scene, and whether anything new came in. If it fails, start a new reviser with the checker's report as its notes (label this `--check 1b`), assemble, run the two scripts again and start one more revision checker. One mend and no more: new checkers find new things every time, so the loop does not close by itself. If it still fails, record what failed, tell the user in the report, and let the blind choice decide.
9. **Keep the revision only if it is preferred.** Make a blind pair of the story the readers read and the story as it now stands with `tools/blind.py` and start a chooser (the `choose-story` role). If the chooser prefers the earlier story, run `python3 tools/assemble.py stories/<name> --restore <number of the earlier copy>`, record `read: round 1, revision not kept`, and go no further: revision has started to cost more than it gives. If it prefers the new one, record `read: round 1, revision kept`. Either way the chooser's answer says what the version it did not choose has that the other lacks. Keep that file: the next editor is handed it, because it is the shortest list there is of good things a revision took out. Every later editor is also handed the earlier editors' notes, so that what one said to keep the next does not cut.

Run a second round, with new readers and without a cutter or a summariser, only if the first revision was kept. Two rounds at most.

**The last pass.** Start a line reader with `pipeline/5-read-line.md` and the story alone (the `read-line` role), and pass its list through an editor (the `editor-line` role, which is also handed the last chooser's answer, the last round's tally and the earlier editors' notes). Then it is a revision like any other: a reviser (`--check line`), the two scripts with the last round's tally, a revision checker, and a blind choice between the story before the pass and after it. Record `line: kept` or `line: not kept`. Last of all, start one more reader who stops on the finished story (`--check final`) and give its line to the user in your report, whatever it says: it is the pipeline's best guess at whether he will be able to follow the story, and he should have it before he reads. A line reader does not know which sentences carried the story. On this pipeline's first run the last pass cut nine lines that readers had marked up, because its editor had never been shown the tally; `tools/changed.py` now prints any such line where the checker and you will see it.

### 6. References

The character and setting cards were written before the story. Now they have to describe it.

Start a reference checker with `pipeline/6-references.md`, the story and the bible, and without the request. It lists where the page and the cards disagree, who and what is on the page without a card, what a picture would need that nothing states, and any two lines of the story that disagree with each other.

Start a new planner (the `planner-references` role) to bring the bible into line with the page: the cards in `bible/characters.md` and `bible/settings.md`, and any fact in `bible/world.md` or `bible/premise.md` that the page contradicts, such as the length, who tells it, or a rule that came out differently. The story wins, and what nothing states is listed as not stated. Lines of the story that disagree with each other go to a reviser as in stage 5, with the checker's list as its notes. If the story changed, check once more with a new reference checker, then stop and tell the user anything that remains. After this, `tools/check_plan.py` no longer checks the plan: the cards now describe a finished page for whoever draws it, and they run longer than a planning card.

## The user can overrule

The take and the voice decide most of what the story will be, so the user is always shown what was not chosen. When you report, give the five takes in two or three lines each, with the shape and how common its writer rated it, and name the three voices. If the user would have chosen otherwise, put their words in `prompt.md` as a later direction and run again from that stage, as under "Trying a prompt again". If their answer shows something about their taste that `taste.md` does not hold, add their words to `taste.md` under "In his words", so that the next choice is nearer.

## Trying a prompt again

When the user wants another story from a prompt that has one, move everything in its folder except `prompt.md` and `art/` into `earlier/01/` (then `02`, and so on) and start from stage 1. The new take writer is not shown the earlier work unless the user says to build on it.

## Reporting back

Tell the user briefly: the title, which take and which voice were chosen and by whom, how long the story is beside the aim and beside what the plan said, the last stopping reader's line and anything it still had to work out, what each stage's checks found and what changed because of them, anything a check still fails, what the last chooser named as the weakest thing in the version it chose, and anything left alone because of the request.
