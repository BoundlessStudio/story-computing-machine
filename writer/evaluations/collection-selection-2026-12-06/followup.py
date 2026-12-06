"""Run the narrowed decision rule against the same sealed finalists and readers."""
import argparse
import shutil

import trial
from book_preference import compare_books
from collection_quality import choose
from collection_selector import prepare, select
from engine import dump, read
from manuscript_audit import audit


def choose_book(arm, work, jobs, live):
    study = work / "narrow"
    fields, incumbents, models = trial.inputs(study)
    cards, votes = prepare(fields, work / "shared", read(trial.ART / "freeze.json")["recipe"], models, jobs, False)
    shelf = read(work / "seed.json") if arm == "candidate" else []
    if live:
        # Identical history and options must get the same underlying reading.
        shutil.copytree(work / arm / "overlaps", study / arm / "overlaps", dirs_exist_ok=True)
    stories, entries = select(fields, incumbents, cards, votes, shelf, study / arm, models, live, picker=choose)
    dump(study / arm / "finished.json", stories)
    dump(study / arm / "entries.json", entries)


def compare_selectors(work, live):
    folder = work / "between-selectors"
    for new, src in (("current", work / "candidate"), ("candidate", work / "narrow/candidate")):
        dump(folder / new / "finished.json", read(src / "finished.json"))
    dump(folder / "candidate/models.json", read(work / "candidate/models.json"))
    compare_books(folder, live)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("candidate", "cold", "books-candidate", "books-cold",
                                           "versus-current", "versus-plain", "previous-books", "between"))
    stage = parser.parse_args().stage
    work = trial.WORK
    study = work / "narrow"
    if stage in ("candidate", "cold"):
        choose_book(stage, work, 6, True)
    elif stage.startswith("books-"):
        audit(trial.PROMPTS, study, stage[6:], "books", 2, True, check_setups=True)
    elif stage.startswith("versus-"):
        trial.compare(stage[7:], study, 10, True)
    elif stage == "previous-books":
        compare_books(study, True)
    else:
        compare_selectors(work, True)
