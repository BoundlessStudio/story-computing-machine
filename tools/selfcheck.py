#!/usr/bin/env python3
"""Check that the pipeline agrees with itself.

    python3 tools/selfcheck.py

The instructions and the scripts were written at different times, and each
describes the other. This checks that they still match: that every file
one of them names exists, that the cards the planner is told to write have
exactly the fields the plan check demands, that the numbers of points and
tests quoted are the numbers there are, and that the labels the readers
are told to write are the labels the scripts read. Run it after changing
any instruction or script.
"""
import importlib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
WORDS = {"twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17,
         "eighteen": 18, "nineteen": 19, "twenty": 20, "twenty-one": 21, "twenty-two": 22,
         "twenty-three": 23, "twenty-four": 24, "twenty-five": 25, "twenty-six": 26,
         "twenty-seven": 27, "twenty-eight": 28, "twenty-nine": 29, "thirty": 30}
problems = []
notes = []


def bad(msg):
    problems.append(msg)
    print("FAIL  " + msg)


def text(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.is_file() else ""


def template(doc, heading):
    """Field names in the first code block after a heading."""
    i = doc.find(heading)
    if i < 0:
        return None
    m = re.search(r"```\n(.*?)```", doc[i:], re.S)
    if not m:
        return None
    return [f.lower() for f in re.findall(r"^- ([A-Z][A-Za-z ]+?):", m.group(1), re.M)]


def main():
    docs = ["CLAUDE.md", "README.md", "stories/README.md"] + sorted(
        "pipeline/" + p.name for p in (ROOT / "pipeline").glob("*.md"))
    # 1. every file named exists
    for rel in docs:
        for name in sorted(set(re.findall(r"\b(?:pipeline|tools|notes)/[\w.-]+\.(?:md|py|txt|json)", text(rel)))):
            if not (ROOT / name).is_file():
                bad("%s names %s, which does not exist" % (rel, name))
    agent = text("CLAUDE.md")
    for p in sorted((ROOT / "pipeline").glob("*.md")):
        if ("pipeline/" + p.name) not in agent:
            bad("CLAUDE.md never mentions pipeline/%s" % p.name)
    for p in sorted(HERE.glob("*.py")):
        if p.name in ("storyfiles.py",):
            continue
        if ("tools/" + p.name) not in agent + text("README.md"):
            bad("neither CLAUDE.md nor README.md mentions tools/%s" % p.name)
    # 2. the scripts load
    mods = {}
    for p in sorted(HERE.glob("*.py")):
        if p.name == "selfcheck.py":
            continue
        try:
            mods[p.stem] = importlib.import_module(p.stem)
        except Exception as e:  # noqa: BLE001
            bad("tools/%s does not load: %s" % (p.name, e))
    # 3. cards in the planner's instructions against the plan check
    plan = text("pipeline/2-plan.md")
    cp = mods.get("check_plan")
    if cp and plan:
        premise_src = re.search(r'for name in \[(.*?)\]:', (HERE / "check_plan.py").read_text(encoding="utf-8"), re.S)
        premise = re.findall(r'"([a-z ]+)"', premise_src.group(1)) if premise_src else []
        pairs = [("### `bible/premise.md`", premise + ["threads"], "premise"),
                 ("### `bible/characters.md`", cp.CHARACTER_FIELDS, "character card"),
                 ("### `bible/settings.md`", cp.SETTING_FIELDS, "setting card"),
                 ("### `outline.md`", cp.SCENE_FIELDS, "scene card")]
        for heading, wanted, label in pairs:
            got = template(plan, heading)
            if got is None:
                bad("pipeline/2-plan.md has no template under %s" % heading)
                continue
            for f in wanted:
                if f not in got:
                    bad("the plan check demands '%s' on the %s; pipeline/2-plan.md's template lacks it" % (f, label))
            for f in got:
                if f not in wanted:
                    bad("pipeline/2-plan.md's %s template has '%s'; the plan check does not look for it" % (label, f))
    # 3b. no template asks for the same field twice
    for rel in docs:
        for block in re.findall(r"```\n(.*?)```", text(rel), re.S):
            for part in re.split(r"^#+ .*$", block, flags=re.M):
                names = re.findall(r"^- ([A-Z][A-Za-z ]+?):", part, re.M)
                for name in sorted({n for n in names if names.count(n) > 1}):
                    bad("%s has a template that asks for '%s' twice" % (rel, name))
    # 3c. the research scripts load
    for p in sorted((ROOT / "research").rglob("*.py")) if (ROOT / "research").is_dir() else []:
        try:
            compile(p.read_text(encoding="utf-8"), str(p), "exec")
        except SyntaxError as e:
            bad("%s does not compile: %s" % (p.relative_to(ROOT), e))
    # 4. numbers quoted against numbers there
    points = len(re.findall(r"^\d+\. \*\*", plan.split("## How to build the middle")[0], re.M))
    m = re.search(r"go down the ([a-z-]+) points", plan)
    if not m or WORDS.get(m.group(1)) != points:
        bad("pipeline/2-plan.md has %d numbered points and says '%s points'" % (points, m.group(1) if m else "?"))
    check = text("pipeline/2-plan-check.md")
    tests = len(re.findall(r"^\d+\. \*\*", check, re.M))
    for rel, doc in (("pipeline/2-plan-check.md", check), ("CLAUDE.md", agent)):
        for word in re.findall(r"\b([a-z]+(?:-[a-z]+)?) tests\b", doc):
            if word in WORDS and WORDS[word] != tests:
                bad("%s says '%s tests'; pipeline/2-plan-check.md has %d" % (rel, word, tests))
    # 5. labels the readers write against labels the scripts read
    needle = mods.get("needle")
    if needle:
        read = set(re.findall(r"[A-Z]{3,}", needle.LINE.pattern))
        for rel in ("pipeline/5-read-cold.md", "pipeline/5-read-prompt.md", "pipeline/5-read-shelf.md"):
            for label in ("DROPPED", "ROSE", "STOPPED"):
                if label not in read or not re.search(r"^%s:" % label, text(rel), re.M):
                    bad("%s and tools/needle.py do not agree about the label %s" % (rel, label))
        if "CUT" not in read or "`CUT:" not in text("pipeline/5-cut.md"):
            bad("pipeline/5-cut.md and tools/needle.py do not agree about the label CUT")
    back = mods.get("compare_plan")
    if back:
        doc = text("pipeline/5-read-back.md")
        for label in back.LABELS:
            if not re.search(r"^%s:" % re.escape(label), doc, re.M):
                bad("tools/compare_plan.py reads the label %s; pipeline/5-read-back.md does not ask for it" % label)
    # 6. habits the pack can name against counts the counter makes
    tells, pack = mods.get("tells"), mods.get("scene_pack")
    if tells and pack:
        _n, rows = tells.measure("One two three. " * 200 + "\n\n“Four five,” he said.\n\n" + "Six seven eight. " * 50)
        made = {r["label"] for r in rows if r.get("label")} | {p[0] for p in tells.PATTERNS} | set(tells.DEFAULTS)
        for label in list(pack.PLAIN) + list(pack.NOT_HABITS):
            if label not in made:
                bad("tools/scene_pack.py names the count '%s'; tools/tells.py does not make it" % label)
        for label in pack.SCRUBBED:
            if label not in made or label not in tells.FLOORS:
                bad("tools/scene_pack.py names '%s' as a count that can be too low; tools/tells.py "
                    "does not treat it so" % label)
        table = tells.norms().get("measures") or {}
        for label in table:
            if label not in made:
                bad("tools/norms.json has '%s'; tools/tells.py does not make that count" % label)
    # 6b. only the cutter may end on CUT: the readers' lists are DROPPED, ROSE and STOPPED
    for rel in ("pipeline/5-read-cold.md", "pipeline/5-read-prompt.md", "pipeline/5-read-shelf.md",
                "pipeline/5-read-line.md", "pipeline/5-read-back.md"):
        if re.search(r"(?m)^`?CUT:", text(rel)):
            bad("%s asks for a line labelled CUT, which tools/needle.py reads as the cutter's list "
                "of paragraphs" % rel)
    # 7. the hand-off table against the role files
    hand = mods.get("handoff")
    if hand:
        used = {v[0] for v in hand.ROLES.values()}
        for p in sorted((ROOT / "pipeline").glob("*.md")):
            if p.name not in used:
                bad("tools/handoff.py has no role that hands out pipeline/%s" % p.name)
        for role, v in sorted(hand.ROLES.items()):
            if not (ROOT / "pipeline" / v[0]).is_file():
                bad("tools/handoff.py role '%s' names pipeline/%s, which does not exist" % (role, v[0]))
            for item in v[3]:
                if item.startswith("pipeline/") and not (ROOT / item).is_file():
                    bad("tools/handoff.py role '%s' hands out %s, which does not exist" % (role, item))
        # every role that the role file says is given the request gets it
        for role, v in sorted(hand.ROLES.items()):
            first = text("pipeline/" + v[0])[:900]
            wants_request = "the request" in first and "without the request" not in first
            if v[0] != "choose.md" and wants_request and "{S}/prompt.md" not in v[3]:
                bad("pipeline/%s says its agent is given the request; tools/handoff.py role '%s' "
                    "does not hand out prompt.md" % (v[0], role))
        # every role this page tells the Agent to use is a role the script has
        for name in sorted(set(re.findall(r"the `([a-z-]+)` role", text("CLAUDE.md")))):
            if name not in hand.ROLES:
                bad("CLAUDE.md names the `%s` role, and tools/handoff.py has no such role" % name)
        # a role that acts on reports must be able to be handed them
        for role, v in sorted(hand.ROLES.items()):
            wants = role in ("planner-revise", "plan-mend", "scene-mend", "reviser", "check-revision")
            if wants != ("NOTES" in v[3]):
                bad("tools/handoff.py role '%s': NOTES is %s its files"
                    % (role, "missing from" if wants else "wrongly in"))
        # every agent type a hand-off names is defined, with a list of tools and nothing wide open
        for kind in sorted({hand.agent_type(role) for role in hand.ROLES}):
            path = ROOT / "agents" / (kind + ".md")
            if not path.is_file():
                bad("tools/handoff.py starts agents as '%s', and agents/%s.md is missing" % (kind, kind))
                continue
            if not (ROOT / ".claude" / "agents" / (kind + ".md")).is_file():
                notes.append("agents/%s.md is not in .claude/agents/ yet, so sessions here will not "
                             "list it (agents/README.md says how to turn it on)" % kind)
            head = path.read_text(encoding="utf-8").split("---")[1] if "---" in path.read_text(encoding="utf-8") else ""
            if ("name: %s" % kind) not in head:
                bad("agents/%s.md does not name itself '%s'" % (kind, kind))
            tools = re.search(r"(?m)^tools:\s*(.+)$", head)
            if not tools:
                bad("agents/%s.md has no 'tools:' line, so it would carry every tool" % kind)
            elif set(x.strip() for x in tools.group(1).split(",")) - {"Read", "Write", "Edit", "Bash"}:
                bad("agents/%s.md lists a tool the pipeline does not need" % kind)
    # 8. the record: every key this page tells the Agent to write is one status.py reads
    block = re.search(r"```\n# Progress\n(.*?)```", text("CLAUDE.md"), re.S)
    status_src = text("tools/status.py") + text("tools/storyfiles.py")
    if block:
        for line in block.group(1).splitlines():
            m = re.match(r"- ([a-z]+)(?: \d+)?:", line)
            if m and ('"%s' % m.group(1)) not in status_src:
                bad("CLAUDE.md records a line beginning '%s:' in progress.md, and tools/status.py "
                    "never reads that key" % m.group(1))
    for key in re.findall(r"[Rr]ecord `([a-z]+)(?: [a-z0-9]+)?: ", text("CLAUDE.md")):
        if ('"%s' % key) not in status_src:
            bad("CLAUDE.md says to record '%s: ...', and tools/status.py never reads that key" % key)
    for n in notes:
        print("NOTE  " + n)
    print("SELFCHECK %s (%d problems)" % ("fail" if problems else "pass", len(problems)))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
