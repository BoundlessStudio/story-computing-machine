# Agent types for the pipeline

Four slim kinds of agent, each with only the tools its job needs. `tools/handoff.py` names the one to use for every role.

| Type | Tools | Used for |
|---|---|---|
| `scm-player` | Read | players at a table read |
| `scm-judge` | Read, Write | guesser, choosers, checkers, readers, cutter, editors |
| `scm-writer` | Read, Write, Edit | take writer, voice writer, scene writers, reviser |
| `scm-planner` | Read, Write, Edit, Bash | the planner, who runs the plan check |

They matter because of what an agent costs before it does anything. In the session that made the first run, a general-purpose agent carried the definition of every tool the session had: about 77,000 tokens before it had read a file. An agent type with two tools, started in the same session and given the same file to read, used 18,700.

## Turning them on

Claude reads agent types from `.claude/agents/` when a session starts. An agent working through a remote link is not allowed to write to `.claude/`, so this step is yours, once, from the top of the repository:

```
mkdir -p .claude/agents
cp agents/scm-*.md .claude/agents/
```

Start a new session afterwards. If the session lists the four `scm-` types, the Agent uses them. If it does not, the Agent uses general-purpose agents and says so in its report.
