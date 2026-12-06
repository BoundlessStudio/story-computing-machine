"""Check a complete draft against the author's original prompt before it can win."""
import json

from engine import READER_SYSTEM, WRITER_SYSTEM, call, dump, read, story

MODE = "prompt-grounding"
CHECK = """Compare the complete manuscript with the author's entire prompt. Which promises are actually missing, contradicted or displaced? Check the literal identities, relationships, setting, rules, sequence, quoted words, speaker, requested form, tone and payoff where the author fixes them. Accept details the reader can infer from the text and alternative interpretations the prompt genuinely leaves open. Take a comic or formal invitation seriously. Only report a mismatch that matters to this particular prompt. For each, give an exact short quote from the prompt as "anchor" and explain specifically what is missing or conflicting in "issue". Return only a JSON array of these objects. Return [] when the story delivers."""
REPAIR = """Revise this complete story to deliver the missed details or experience in the author's original prompt. Preserve its particular invented situation, the characters' voices, its strongest scenes and anything already working. Make a small natural correction where that will do. If an event, the form or the emotional payoff conflicts with the prompt, repair the affected scenes so the change matters in the story. Read the result as fiction. Return only the complete revised manuscript."""


def issues(raw, prompt):
    notes = json.loads(raw)
    if not isinstance(notes, list):
        raise ValueError("Expected a list of prompt mismatches")
    source = " ".join(prompt.split())
    for row in notes:
        if (not isinstance(row, dict) or set(row) != {"anchor", "issue"}
                or not all(isinstance(v, str) and v.strip() for v in row.values())
                or " ".join(row["anchor"].split()) not in source):
            raise ValueError("Each mismatch needs a quoted prompt detail and its explanation")
    return notes


def review_draft(cache, key, prompt, models, original, text, live):
    source = original
    for attempt in (1, 2):
        message = f"{CHECK}\n\nOriginal writing prompt\n{prompt}\n\nComplete story\n{text}\n"
        notes = call(cache / "prompt-checks" / f"{key}-{attempt}.json", models["reader"],
                     message, READER_SYSTEM, lambda raw: issues(raw, prompt), live)
        if not notes:
            break
        message = (f"{REPAIR}\n\nOriginal writing prompt\n{prompt}\n\nComplete story\n{text}\n\n"
                   f"Reader's findings\n{json.dumps(notes, ensure_ascii=False)}\n")
        source = cache / "prompt-revisions" / f"{key}-{attempt}.json"
        text = call(source, models["writer"], message, WRITER_SYSTEM, story, live)
    # File the real response that entered the ballot. Keep the first prose and each check separately.
    dump(cache / "generation" / f"{key}.json", read(source))
    return text
