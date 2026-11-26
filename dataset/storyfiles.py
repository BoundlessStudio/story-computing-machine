"""Read stories and split them into paragraphs, speech and words.

Shared by build.py and tells.py. Standard library only.

It also still reads the plan and outline files of a staged pipeline that
was removed on 2026-11-26. Nothing calls those parts now.
"""
import re
from pathlib import Path

WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’\-]*")


def words(text):
    """Number of words in a piece of text."""
    return len(WORD.findall(text))


def read(path):
    path = Path(path)
    if not path.is_file():
        return None
    return path.read_text(encoding="utf-8")


def title(text):
    """The first '# ' heading, or None."""
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return None


def sections(text):
    """Split on '## ' headings. Returns [(heading, body)], in order."""
    out, head, body = [], None, []
    for line in text.splitlines():
        if line.startswith("## "):
            if head is not None:
                out.append((head, "\n".join(body)))
            head, body = line[3:].strip(), []
        elif head is not None:
            body.append(line)
    if head is not None:
        out.append((head, "\n".join(body)))
    return out


def items(body):
    """Top-level '- ' list items, each with its indented continuation lines."""
    out, cur = [], None
    for line in body.splitlines():
        if line.startswith("- "):
            if cur is not None:
                out.append("\n".join(cur))
            cur = [line[2:]]
        elif cur is not None and (line.startswith(" ") or line.startswith("\t")):
            cur.append(line)
        elif cur is not None and not line.strip():
            cur.append("")
        elif cur is not None:
            out.append("\n".join(cur))
            cur = None
    if cur is not None:
        out.append("\n".join(cur))
    return [i.rstrip() for i in out]


def speech(paragraph):
    """The stretches of one paragraph that are spoken aloud.

    Double quotation marks, straight or curly. Each paragraph is read on its
    own, so one unmatched mark cannot turn the rest of a story inside out. A
    quote still open at the end of a paragraph is speech to the end of it:
    that is how a speech running over several paragraphs is printed.
    """
    out, start = [], None
    for i, ch in enumerate(paragraph):
        if ch == "\u201c":
            if start is None:
                start = i + 1
        elif ch == "\u201d":
            if start is not None:
                out.append(paragraph[start:i])
                start = None
        elif ch == '"':
            if start is None:
                start = i + 1
            else:
                out.append(paragraph[start:i])
                start = None
    if start is not None:
        out.append(paragraph[start:])
    return [s for s in out if s.strip()]


def fields(body):
    """'- Name: value' items as a dict. The value keeps continuation lines."""
    out = {}
    for item in items(body):
        first, _, rest = item.partition("\n")
        name, sep, value = first.partition(":")
        if not sep:
            continue
        value = value.strip()
        if rest.strip():
            value = (value + "\n" + rest).strip("\n")
        out[name.strip().lower()] = value
    return out


def prose(body):
    """Text that is neither a heading nor a list item."""
    keep, in_item = [], False
    for line in body.splitlines():
        if line.startswith("#"):
            in_item = False
            continue
        if line.startswith("- "):
            in_item = True
            continue
        if in_item and (line.startswith(" ") or line.startswith("\t")):
            continue
        if line.strip():
            in_item = False
            keep.append(line)
    return "\n".join(keep)


def scene_cards(outline_text):
    """[(number or None, name, fields, raw body)] for each '## Scene N: name'."""
    out = []
    for head, body in sections(outline_text):
        m = re.match(r"(?i)scene\s+(\d+)\s*[:.\-]?\s*(.*)", head)
        if not m:
            continue
        out.append((int(m.group(1)), m.group(2).strip(), fields(body), body))
    return out


def as_int(value):
    """First whole number in a field such as '4,500 words', or None."""
    if value is None:
        return None
    m = re.search(r"\d[\d,]*", value)
    return int(m.group(0).replace(",", "")) if m else None


def names_in(value):
    """Names in a 'Who is there' field. Anything (in brackets) is background."""
    value = re.sub(r"\([^)]*\)", " ", value or "")
    parts = re.split(r",|;|\band\b|\n", value)
    return [p.strip(" .") for p in parts if p.strip(" .")]


def matches(name, known):
    """True if a name refers to one of the known card headings."""
    def plain(s):
        s = re.sub(r"\s+", " ", s.lower()).strip(" .")
        return s[4:] if s.startswith("the ") else s

    n = plain(name)
    if not n:
        return True
    for k in known:
        k = plain(k)
        if n == k or n in k or k in n:
            return True
    return False


def scene_files(folder):
    """{number: path} for scenes/NN.md."""
    out = {}
    d = Path(folder) / "scenes"
    if d.is_dir():
        for p in sorted(d.glob("[0-9][0-9].md")):
            out[int(p.stem)] = p
    return out


def scene_text(path):
    """A scene file's prose, without any heading line it may carry."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    while lines and (not lines[0].strip() or lines[0].startswith("#")):
        lines.pop(0)
    return "\n".join(lines).strip()


def progress(folder):
    """Keys recorded in progress.md, e.g. {'take': '3, chosen by the user'}.

    A key that appears more than once keeps its last value, and 'read' also
    counts how many rounds are recorded under 'read rounds'.
    """
    out = {}
    text = read(Path(folder) / "progress.md")
    if not text:
        return out
    rounds = 0
    for item in items(text):
        key, sep, value = item.partition(":")
        key = key.strip().lower()
        if not sep and key == "done":
            out["done"] = ""
            continue
        if not sep:
            continue
        m = re.match(r"scene\s+(\d+)$", key)
        if m:
            key = "scene %02d" % int(m.group(1))
        if key == "read":
            rounds += 1
        out[key] = value.strip()
    if rounds:
        out["read rounds"] = str(rounds)
    return out
