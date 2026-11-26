# Story Computing Machine

I give the Agent a writing prompt, sometimes with images or additional directions. It has the idea built into a short story in stages, checks each stage before building on it, and asks me to choose the take and the voice.

## Using it

Open this repository with Claude and give it a prompt:

```text
[WP] Every city has a ghost assigned to it. Tonight, ours resigns.

About 3,000 words. Melancholy but hopeful.
```

Attach images if the story should draw on them. Directions can be added at any point and are kept with the prompt.

What happens then:

1. **Takes.** One agent writes down the story everybody would write from the prompt. A script draws a shape for each of four takes by dice: the rises and falls in the central person's fortunes, and whether they get what they wanted, with at least two endings that are mixed. Then a writer sets out five different stories the prompt could become, one of them the straight version and the other four built on the drawn shapes. I pick one.
2. **Plan.** A planner turns that take into a two-page plan: the rules of the world, a short card for each person and place, and a card for each scene, with everything the ending turns on planted earlier. The middle is built from tries that fail, each one closing a way out, and three scenes are marked as the point of no return, the setback and the climax. The plan also has to say what the central person must choose between and what each way costs, what is at stake for them and for everyone else, how large the story is in figures, and the scene in which it turns out to be larger than it looked. A script, two checkers and a reader test the plan, and it is revised until it passes. If revising it made it duller, a blind reader says so and what was lost is put back.
3. **Voice.** A writer writes the opening three times in three voices: one plain, one that takes a risk with the form, and one told by a teller with opinions, the way most of the books on my shelf are. I pick one.
4. **Scenes.** The story is written one scene at a time, in the chosen voice. Each scene's writer is handed only what that scene needs: its own card, the next one, and the cards for the people in it. Each scene is checked against its card, the facts and the voice, every spoken line is checked for whether a listener could follow it, and scripts count the habits of unedited and machine-written prose against what published fiction does, including prose scrubbed so clean that no published book resembles it, before the next scene is started. Every scene but the short linking ones is written twice and one version is chosen blind. The first scene is always written twice and chosen on its first page, the way an editor would. For the scenes the story stands on, the second version is written from a table read, in which each person is played separately by someone who knows only their own side.
5. **The whole story.** Three fresh readers read it and mark, paragraph by paragraph, where their attention dropped. One of them reads as the owner of my bookshelf and says what the nearest book on it has that the story lacks. A fourth is made to cut a tenth of it. A fifth tells the story back without having seen the plan, and a script sets that account beside the plan to see whether the story on the page is the one that was planned. A script adds up where they agree, an editor sends that back to the scenes it belongs to, and the revision is kept only if a reader who does not know which is which prefers it.
6. **References.** The character and setting cards are brought into line with the finished story, for generating images later.

If I say to run without stopping, readers make the two choices for me and I am shown the options afterwards.

## What's here

- [CLAUDE.md](CLAUDE.md) holds the Agent's instructions: the stages, what is checked at each, and where I choose.
- [pipeline/](pipeline/) holds one file of instructions for each job in the pipeline. Each agent is handed its own file and little else.
- [tools/](tools/) holds the scripts the Agent runs. `status.py` says where a story stands and what comes next. `draw.py` draws the shapes for the takes. `check_plan.py` checks that a plan is complete, short and adds up, that its turns come late and that someone fails before anyone wins. `scene_pack.py` puts together what one scene's writer, or one player at a table read, is allowed to know. `blind.py` makes a blind pair out of two versions. `assemble.py` joins the scenes, numbers the paragraphs for the readers and keeps a copy that can be put back. `needle.py` adds up where the readers' attention dropped. `compare_plan.py` sets a blind summary of the finished story beside the plan. `pace.py` shows how fast each scene moves. `dialogue_profile.py` counts how the people in a scene talk, and `tells.py` runs the reports a manuscript analyser would, with limits taken from `norms.json`. `selfcheck.py` checks that the instructions and the scripts still agree with each other, and is run after any change to either. `calibrate.py` rebuilds `norms.json` from books of my choosing: I put plain-text copies in `shelf/`, which Git ignores, and only numbers are kept. Two lists are mine to edit: `tells.txt`, the stock phrases, and `defaults.txt`, the names every model reaches for.
- [taste.md](taste.md) holds my standing taste: what I enjoy in a story and what I have sent back. It goes with every prompt.
- [notes/](notes/) records the research the pipeline was built from. [machine-comparison.md](notes/machine-comparison.md) takes the other story machines apart, sets each stage of this one beside them, and says what the studies with human judges found. [commercial-tools.md](notes/commercial-tools.md) goes through the products authors pay for and what was taken from each. [stakes-size-and-instruments.md](notes/stakes-size-and-instruments.md) runs the scripts on stories I had already judged and on 437 samples of published fiction, and records what writers and editors do for size, danger, choice and payoff.
- [research/writingprompts/](research/writingprompts/) holds the scripts that build a table of prompts from r/WritingPrompts with the stories readers ranked first, from a published research collection, and compare the winners with the stories they beat. The table goes in `shelf/writingprompts/`, which Git ignores. [writingprompts-sample.md](notes/writingprompts-sample.md) says what was found and what it changed.
- [stories/](stories/README.md) has one folder per prompt.
