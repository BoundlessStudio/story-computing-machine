"""Run the released finalist generator and elect winners in the context of other prompts."""
import json

from alternate_writer import write_alternatives
from collection_quality import choose as choose_with_quality
from collection_selector import choose, load_rosters, prepare, select
from engine import digest, dump, read
from winner_history import with_history


def write_collection(prompts, directory, cache, recipe, models, jobs, live=True):
    prior = directory / "independent"
    winners = write_alternatives(prompts, prior, cache, recipe, models, jobs, live)
    fields, incumbents = load_rosters(prompts, winners, prior / "selection", cache)
    folder = directory / "collection"
    cards, votes = prepare(fields, folder, recipe, models, jobs, live)
    policy = recipe.get("selection_policy", "least-overlap")
    picker = {"least-overlap": choose, "narrow": choose_with_quality}[policy]
    use_starter = recipe.get("starter_shelf", True)
    selected, decisions = {}, {}
    # Commit one finished pick at a time. Other batches can publish between prompts.
    for pid, row in fields.items():
        signature = digest(json.dumps([policy, use_starter, pid, row["prompt"], incumbents[pid],
                                       [[k, digest(t)] for k, t in row["stories"].items()]], ensure_ascii=False))
        section = folder / "by-prompt" / digest(pid)[:24]

        def decide(shelf, evidence):
            chosen, entries = select({pid: row}, incumbents, cards, votes, shelf, evidence, models, live, picker)
            return chosen, entries, evidence

        chosen, _, evidence = with_history(section, signature, decide, live, use_starter)
        selected.update(chosen)
        decisions.update(read(evidence / "decisions.json"))
    dump(folder / "decisions.json", decisions)
    selection = read(prior / "selection/selection.json")
    for pid, row in decisions.items():
        label = row["selected"]
        selection["selected"][pid] = {"draft": label, "previous": row["previous"], "settled": True,
                                      "sha256": selection["rosters"][pid][label], "finished_sha256": row["sha256"]}
    selection["collection_decisions"] = (folder / "decisions.json").relative_to(directory).as_posix()
    dump(directory / "selection/selection.json", selection)
    return selected
