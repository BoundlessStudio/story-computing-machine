"""Compare an actual-winners-only book with the old release and the seeded book."""
import argparse
import trial
from book_preference import compare_books
from engine import dump, read


def layout(work, variant, target):
    parent = work if variant == "first" else work / "narrow"
    folder = parent / ("empty-vs-" + target)
    for label, source in (("candidate", parent / "cold"),
                          ("current", work / "current" if target == "release" else parent / "candidate"),
                          ("plain", work / "plain")):
        dump(folder / label / "finished.json", read(source / "finished.json"))
    dump(folder / "candidate/models.json", read(parent / "cold/models.json"))
    return folder


def run(work, variant, target, action, live):
    folder = layout(work, variant, target)
    if action == "books":
        compare_books(folder, live)
    else:
        trial.compare(action, folder, 10, live)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("variant", choices=("first", "narrow"))
    p.add_argument("target", choices=("release", "seeded"))
    p.add_argument("action", choices=("books", "plain", "current"))
    args = p.parse_args()
    run(trial.WORK, args.variant, args.target, args.action, True)
