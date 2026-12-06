"""Summarize all tested selectors and replay the released reading copy."""
import argparse
import shutil
import tempfile
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

import followup
import history_trial
import results
import trial
from book_preference import compare_books
from compare import write_zip
from engine import dump, read
from evidence_inventory import evidence_digest
from manuscript_audit import audit
from write import save_text


def versions(work):
    for rule, parent in (("least-overlap", work), ("narrow", work / "narrow")):
        for arm in ("candidate", "cold"):
            comparisons = parent if arm == "candidate" else parent / "empty-vs-release"
            yield rule, arm, parent, comparisons


def votes(folder):
    return {o: read(folder / f"{o}-key.json").get(v["choice"], "same")
            for o, v in read(folder / "results.json").items()}


def compare_empty(work, live):
    d = work / "between-empty"
    for label, src in (("candidate", work / "narrow/cold"), ("current", work / "cold")):
        dump(d / label / "finished.json", read(src / "finished.json"))
    dump(d / "candidate/models.json", read(work / "candidate/models.json"))
    compare_books(d, live)


def compare_finalists(work, live):
    folder = work / "between-finalists"
    for label, source in (("candidate", work / "narrow/candidate"), ("current", work / "cold")):
        dump(folder / label / "finished.json", read(source / "finished.json"))
    dump(folder / "candidate/models.json", read(work / "candidate/models.json"))
    compare_books(folder, live)


def counts(work):
    old = read(work / "current/finished.json")
    plain = read(work / "plain/finished.json")
    data = {"current": results.book(work, "current"), "variants": {}, "direct_book_votes": {}}
    for rule, arm, parent, comparisons in versions(work):
        final = read(parent / arm / "finished.json")
        selections = read(parent / arm / "decisions.json")
        fields, previous, _ = trial.inputs(work)
        if set(final) != set(fields) or set(selections) != set(fields):
            raise ValueError("Incomplete finalist choices")
        for p, d in selections.items():
            if d["previous"] != previous[p] or fields[p]["stories"][d["selected"]] != final[p]:
                raise ValueError("Selected story differs from the fixed pool")
        data["variants"][rule + "/" + arm] = {
            "book": results.book(parent, arm), "book_preference": votes(comparisons / "book-preference"),
            "preferences": {c: results.preferences(comparisons, c, final, ref)
                            for c, ref in (("current", old), ("plain", plain))},
            "changed": [p for p in final if old[p] != final[p]],
        }
    for label, folder in (("narrow_vs_least_seeded", work / "between-selectors"),
                          ("narrow_vs_least_empty", work / "between-empty"),
                          ("narrow_seeded_vs_least_empty", work / "between-finalists"),
                          ("empty_vs_seeded_least", work / "empty-vs-seeded"),
                          ("empty_vs_seeded_narrow", work / "narrow/empty-vs-seeded")):
        data["direct_book_votes"][label] = votes(folder / "book-preference")
    return data


def reading_files(work, decision):
    rule, arm = decision["variant"].split("/")
    parent = work if rule == "least-overlap" else work / "narrow"
    comparisons = parent if arm == "candidate" else parent / "empty-vs-release"
    with tempfile.TemporaryDirectory() as tmp:
        view = Path(tmp)
        for alias, source in (("current", work / "current"), ("candidate", parent / arm)):
            dump(view / alias / "finished.json", read(source / "finished.json"))
        dump(view / "candidate/decisions.json", read(parent / arm / "decisions.json"))
        other = "cold" if arm == "candidate" else "candidate"
        for alias, src in (("current", work / "audit/current/books"), ("candidate", parent / "audit" / arm / "books"),
                           ("cold", parent / "audit" / other / "books")):
            shutil.copytree(src, view / "audit" / alias / "books")
        shutil.copytree(comparisons / "book-preference", view / "book-preference")
        return {"WINNERS.md": results.reading_copy(view),
                "READINGS.md": results.editorial_reading(view, "Empty-history run" if arm == "candidate"
                                                         else "Same selector with a starter collection")}


def check_freezes():
    results.check_inputs()
    for filename in ("followup-freeze.json", "history-freeze.json"):
        for name, sha in read(trial.ART / filename).items():
            if evidence_digest(trial.ROOT / name) != sha:
                raise ValueError(f"Frozen follow-up differs at {name}")


def replay(work):
    # Reconstruct the original selector and its frozen raw inputs first.
    results.replay(work)
    with ZipFile(trial.ART / "followups.zip") as archive:
        for name in archive.namelist():
            path = PurePosixPath(name)
            if path.is_absolute() or ".." in path.parts or ":" in name or "\\" in name or path.suffix != ".json":
                raise ValueError("Invalid follow-up archive")
            dest = work.joinpath(*path.parts)
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("xb") as f:
                f.write(archive.read(name))
    study = work / "narrow"
    for arm in ("candidate", "cold"):
        followup.choose_book(arm, work, 4, False)
        audit(trial.PROMPTS, study, arm, "books", 2, False, check_setups=True)
    for control in ("current", "plain"):
        trial.compare(control, study, 4, False)
    compare_books(study, False)
    followup.compare_selectors(work, False)
    compare_empty(work, False)
    compare_finalists(work, False)
    for rule in ("first", "narrow"):
        for target, action in (("release", "books"), ("seeded", "books"), ("release", "plain"), ("release", "current")):
            history_trial.run(work, rule, target, action, False)
    if counts(work) != read(trial.ART / "comparison.json"):
        raise ValueError("The replayed selector comparisons differ")
    for name, text in reading_files(work, read(trial.ART / "decision.json")).items():
        if (trial.ART / "published" / name).read_text(encoding="utf8") != text:
            raise ValueError(f"Released reading copy differs at {name}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=("compare-empty", "compare-finalists", "package", "publish-copies", "replay"))
    stage = p.parse_args().stage
    check_freezes()
    if stage == "compare-empty":
        compare_empty(trial.WORK, True)
    elif stage == "compare-finalists":
        compare_finalists(trial.WORK, True)
    elif stage == "package":
        dump(trial.ART / "comparison.json", counts(trial.WORK))
        entries = {f.relative_to(trial.WORK).as_posix(): f.read_bytes()
                   for section in ("narrow", "between-selectors", "between-empty", "between-finalists",
                                   "empty-vs-release", "empty-vs-seeded")
                   for f in (trial.WORK / section).rglob("*.json")}
        write_zip(trial.ART / "followups.zip", entries)
    elif stage == "publish-copies":
        folder = trial.ART / "published"
        folder.mkdir(exist_ok=True)
        for name, text in reading_files(trial.WORK, read(trial.ART / "decision.json")).items():
            save_text(folder / name, text)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            replay(Path(tmp))
        print("Verified all four selection histories, matched ballots, whole-book readings and the released manuscripts.")
