"""Blind paired reading of two whole books. Identical stories are presented once."""
import json
from trial import PROMPTS, WORK
from engine import READER_SYSTEM, call, digest, dump, parallel, read

QUESTION = """Read these two collections of complete stories responding to the same prompts. Identical entries appear once under Both. Which collection would you rather keep reading for the experiences these prompts promised? Consider the complete books, the individual stories, and anything you found repetitive. Give concrete examples of why, including where the other collection offered something you missed. You may find them equally good. Return JSON with "choice" (one, two or same) and "reason" (your reading)."""


def compare_books(work, live):
    versions = {a: read(work / a / "finished.json") for a in ("current", "candidate")}
    first = sorted(versions, key=lambda a: digest(json.dumps(versions[a], sort_keys=True)))
    prompts = sorted(PROMPTS, key=lambda p: digest("paired books\n" + PROMPTS[p]))
    models = read(work / "candidate/models.json")

    def ballot(order):
        labels = first if order == "forward" else first[::-1]
        texts = [QUESTION]
        for pid in (prompts if order == "forward" else reversed(prompts)):
            a, b = (versions[label][pid] for label in labels)
            texts.extend(["Writing prompt\n" + PROMPTS[pid], "Both\n" + a] if a == b else
                         ["Writing prompt\n" + PROMPTS[pid], "One\n" + a, "Two\n" + b])

        def parse(raw):
            row = json.loads(raw)
            if (not isinstance(row, dict) or set(row) != {"choice", "reason"}
                    or row["choice"] not in ("one", "two", "same")
                    or not isinstance(row["reason"], str) or not row["reason"].strip()):
                raise ValueError("Invalid book preference")
            return row

        folder = work / "book-preference"
        dump(folder / f"{order}-key.json", dict(zip(("one", "two"), labels)))
        return call(folder / f"{order}.json", models["reader"], "\n\n".join(texts),
                    READER_SYSTEM, parse, live)

    dump(work / "book-preference/results.json",
         parallel("Reading both books", 2, ["forward", "reverse"], ballot))


if __name__ == "__main__":
    compare_books(WORK, True)
