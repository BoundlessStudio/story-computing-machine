# The first full run of the pipeline

One prompt was taken through every stage on 25 and 26 November 2026: `stories/what-the-town-owed-her/`, drawn by dice from the existing prompts. The run's own log, with every fault as it turned up, is `tmp/runs/what-the-town-owed-her/test-log.md` (forty entries). This note is the short version: what the run showed about the machine, what was changed because of it, and what is still wrong.

## What came out

"What the Town Owed Her", 3,854 words in four scenes. The take and the voice were chosen by readers holding `taste.md`, not by the user. Nobody who read the whole story would have put it down, in either round. Every revision was kept only because a reader who did not know which version was which preferred it: the plan, each heavy scene, both rounds and the last pass.

That is all the run could say about quality, and it was wrong where it mattered. Jamie read the story on 26 November: "its not very good; its confusing and didn't really following along". Six machine readers had passed a story its owner could not follow. The section "The story could not be followed" below is about why, and what was changed.

## What broke, and what was changed

Forty entries; the ones that changed the machine:

- **The plan would not close.** Failures went 13, 7, 5 over three full rounds, each costing more than the story. Now two rounds, a last revision by a new planner, and one mend check.
- **Length.** The data's aim is 600 to 900 words. The plan held 23 steps and came out at 1,990 on paper and 3,854 on the page. `check_plan.py` now warns when the steps cannot be played in the words (about 190 words a step). That fix has not been tested: it only takes effect on the next plan.
- **Hand-offs typed by hand went wrong.** Three scene writers were started without the user's request. `tools/handoff.py` now prints every agent's message and files, and `selfcheck.py` checks its table against the role files.
- **Player sheets leaked.** Each player at a table read was shown what everybody wants. Fixed, along with two smaller gaps: who is in the room, and what has already been said in front of them.
- **The tally was miscounting.** `needle.py` read the readers' sentence about what to shorten as a list of paragraphs. Fixed in the label, in the script and in the self-check.
- **Good lines were being lost.** A chooser's note on what the losing version had was written down and given to nobody; it now goes to the next editor. The last pass cut nine lines readers had marked up because its editor had no record of them; it now gets that record, and the last pass goes through a blind choice like every other revision.
- **Records fell behind the page.** At stage 5 the list of established facts is now corrected from the writers' reports before anything is checked.
- **My own additions.** Twice I added an instruction of my own to a writer's message ("do not make it longer"), and the story lost its best joke to pay for a sentence. `CLAUDE.md` now says in so many words to add nothing.

## What the run showed that is not a fault

- Two versions and a blind choice worked every time it was used, and what the loser had was worth carrying over.
- The table read produced the lines readers liked best and the narrator could not have written from a card. It also found where the plan had given people no reason. It is a source of talk and not a test of it: the checker marked two of its lines.
- New checkers find new things. Every gate needs a stopping rule or it does not stop.
- Editors disagree with each other for good reasons. Each one now sees the earlier ones' notes.

## The story could not be followed

This is the run's main result, and none of the forty log entries has it, because no check in the pipeline could see it.

**What was wrong with the story.** It never says in plain words what the chair is for, what is under the floor, why Win has sat in it since 1965 or what anyone stands to lose. A reader meets a hand that has lain on a chair arm "since 1965", a flower that dies on a landing, "a hand of its own name", "nine tonight", and is left to put the rules together. The opening page raises twelve questions and answers none. It is told by an "I" who is never placed. The plan behind it had three rules of forty words each, which were really seven or eight rules, and twelve facts.

**Why the pipeline made it that way.** Every instrument pushed toward leaving things unsaid, and nothing pushed back.

- The plan allowed two things a scene to be told to the reader, against fifteen rules and facts. A scene card's `Holds back` line could hold back how the world works: scene 1's read "Why the flower died".
- The scene checker marked a line said `FOR THE READER`, and the cure every time was to cut it. The cutter had to remove a tenth of the story and counted "overexplain". The line reader quoted lines that "say it twice". The first editor cut "three speeches that brief the reader".
- "Start where the prompt stops" came from the stories readers of r/WritingPrompts rank first. Those readers have the prompt on the screen above the story. A reader of a story on its own has nothing.
- Every checker held the pack or the plan and so already knew the rules. The readers who held only the story are built like the writer: they piece a world together from hints at once and do not notice having done it. The last chooser did say that the story "never says why the chair accepts Nadia's hand", and I passed that on as a weak spot instead of seeing what it meant.
- `taste.md` already said a story for him "should be easy to follow" and quoted him asking for "something simpler... not tricks, no weird setup". The choosers who held it picked the most intricate take and the most mannered voice all the same.

**A reader that sees it.** `pipeline/5-read-stops.md` is a reader who is handed the story in parts and must write down, before opening the next part, what has happened, how the world works with the sentence that said so, what the danger is, what it is still waiting to be told, and what it had to read twice. It cannot use what it has not yet opened, which is the one way found here to make a machine reader's knowledge run out where a person's does. On the story Jamie read its line was:

`STOPS parts=5 pieced=14 never=6 late=3 twice=25 opening=unclear`

Fourteen rules pieced together or guessed, six questions never answered, three rules told after they were needed, twenty-five places read twice, and an opening from which it could not say what was going on. The six ordinary readers reported none of this.

**What was changed.**

- The reader is assumed to have the page and nothing else: not the prompt, not the take, not the plan. That is now the first principle in `CLAUDE.md`.
- *Takes* carry the situation in two plain sentences, and one that cannot be said that way is too complicated.
- *The plan* has two new fields, `In plain words` and `First page`. Rules are one sentence of twenty-five words each, three at most, and eight facts. Every rule is told to the reader in plain words no later than the first scene that depends on it, and the first scene tells the situation; `check_plan.py` fails a plan with fewer told lines than rules or with nothing told in scene 1. Two new tests for the plan checkers, 27 and 28.
- *Scene writers* read "The reader has only the page" before anything else: facts are said, feelings may be shown; hold back what will happen, never what is going on; an "I" is somebody. The scene checker's first section is now what a reader would know, with a sentence quoted for each thing and a grade, and a scene fails on it.
- *Choosers* are told that what can be followed comes first, and why they are the wrong readers to trust on it.
- *Stage 5 starts with the reader who stops.* If its line is not clear, an editor who holds that one report, one reviser and a new stopping reader make a clarity pass before any other reader is spent on the story. The cutter, the line reader and the reviser may not remove the first plain statement of a rule, the danger, the choice or the cost, and the revision checker fails a revision that does. The finished story gets one more stopping reader, and its line goes to the user with the story.
- His words are in `taste.md` and in the story's `prompt.md`.

**The clarity pass, tried on the story he read.** An editor holding only the stopping reader's report wrote 36 notes, each naming a paragraph and the plain thing to be said there. One reviser carried out 35 and declined one that needed a scene card changed. The first page now says, in the narrator's voice, what Win is doing in the chair, what her hand holds shut, that she cannot lift it until somebody takes her place, and that the Pruetts were meant to and never did. A new stopping reader, given only that page, could say what the story is about; the first reader could not. Its line:

`STOPS parts=5 pieced=7 never=13 late=3 twice=21 opening=unclear`

Rules pieced together fell from 14 to 7. Three rules are still told after they are needed, there are still 21 places read twice, the first page still does not say who Nadia is or what she wants, and nobody ever learns who the "I" is. The story grew from 3,854 words to 4,809. `never` went up, from 6 to 13, which showed a fault in the count and not in the story: the second reader listed more questions, most of them open ends such as where a pie tin went. The reader is now told to mark each unanswered question `NEEDED` or `OPEN END` and only the first is counted, and the opening is reported as the things missing from it.

So one pass made the story easier to follow and did not make it clear. A world with this many parts cannot be explained into being followed. That is settled in the take and the plan, which is where most of the changes above are.

## After the run: what was changed next, and how each change was tested

On 26 November the faults the run left open were worked through. Nothing here has been through a second full run. Each change was tried against run 1's own files where that was possible, and the list says which were and which were not.

- **A plan must state a length its steps can be played in.** Run 1's plan gave 23 steps 1,990 words and was written at 3,854: 168 words a step, and no scene under 148. `tools/check_plan.py` now fails a card that gives its steps fewer than 120 words each, and a plan whose steps cannot be played in its `Length`. The planner may cut steps or state the true length; either passes. Takes carry a `Runs to` line counted the same way, so the readers who choose a take see what it costs. *Tested:* on run 1's plan as it stood before writing, the script now fails on exactly those five lines and says the story would run to about 3,910 words. It ran to 3,854. *Not tested:* what a planner does when told this.
- **No agent is continued.** Every step is handed to a new agent with files, and `tools/handoff.py` prints every hand-off, so the Agent types nothing but the turns of a full table read. A scene is mended by a new scene writer, a plan revised by a new planner. *Tested:* in run 1 itself, where new writers put back lines, mended a voice and repaired a marked turn at about 110,000 tokens against about 200,000 for a continued one, and each passed its check. Every role's hand-off was printed against run 1's files.
- **Stage 5 is one reviser and one checker.** `pipeline/5-revise.md` gives one new writer every scene and the editor's notes. `tools/changed.py` lists exactly what the revision changed and marks as LOST any paragraph readers had marked up. `pipeline/5-check-revision.md` gives one checker that list and six questions. *Tested by replay:* run 1's second-round notes were given to one reviser on the story as it stood before that round. It carried out all sixteen notes and changed 39 paragraphs (the four writers had changed 40) for 165,000 tokens; the checker took 141,000. Run 1 spent about 1.2 million on the same step. A blind chooser, given the one-reviser story and run 1's four-writer story, preferred the one-reviser story. That is one comparison. The checker failed the replay on two lines of the facts record, which was my doing: the scratch copy carried the record from the end of the run. `changed.py` was also run on a rebuilt copy of the last pass's unnoticed cut and marked both lines LOST.
- **The full table read is kept for the climax.** Other heavy scenes get a short read: each player answers once with what their person most wants to say, what they would refuse, and what they would ask. The full read is capped at six turns each. *Not tested.* The full read's version won two scenes of three in run 1, so this is a cut in cost that may cost quality; `progress.md` records which read each scene had, and the fullest run can be asked for.
- **A scene that passes is not mended for habits alone.** The line reader sees them again with the whole story in front of it. *Not tested.*
- **The last stage corrects the whole plan.** The planner at stage 6 now brings `bible/world.md` and `bible/premise.md` into line as well as the two card files, and `check_plan.py` stops judging the cards once they describe a finished page. *Tested:* the script on run 1's finished folder.
- **Later editors see earlier editors' notes,** and the self-check now fails when the instructions name a role the hand-off script lacks or a record key the status script does not read. *Tested:* both on a planted mistake.

- **Slim agents.** A general-purpose agent in the session that made run 1 carried the definition of every tool the session had: about 77,000 tokens before it had read a file. An agent type with two tools, started in the same session and given the same file to read, used 18,700. `agents/` now defines four slim types for the pipeline (read only; read and write; read, write and edit; the same with a shell for the planner), and every hand-off names the one to use. *Measured, not yet used:* agent types are read from `.claude/agents/` when a session starts, and an agent on a remote link may not write there, so Jamie copies them in once (`agents/README.md`). If the next session lists them, each of a run's hundred-odd agents costs about a quarter of what it did.

What these should save, from run 1's figures. The structural changes: the plan about 1.6 million tokens, the reads 2 to 3 million, stage 5 about 4 million, so roughly 9 to 10 million for the same story in place of about 17. The slim agents, if the session loads them, take about 58,000 tokens off every agent start and every carried turn that remains, which is more than half of what is left. Both figures are estimates from one run, and the continued messages of run 1 could not be metered exactly.

## What is still wrong

- **Whether he can follow the next one.** The stopping reader agreed with Jamie about one story. That is one data point. It is still a machine reading a machine, and the only test of the changes above is another story that he reads.
- **Cost.** Still large until a session loads the slim agent types. A story needs about a hundred agents even after the cuts above.
- **Length.** The plan now has to tell the truth about its length. Nothing yet shows whether, told the truth, the planner and the choosers will pick stories near the aim or go on picking large ones and saying so.
- **The short read** has never been run.
- **One story.** Every count here is from a single run: the read's version won two scenes of three, three editors, three choosers. None of it is a rate yet.
- **The judges.** Everything that decided anything was a model reading a model. The norms behind the counts are 1961 fiction and Reddit until they are measured on Jamie's own shelf.
