"""Acquire matched releases, candidates and single drafts for a frozen group of prompts."""
import argparse

from brief_writer import MODE, write_with_brief
from engine import OPENING, WRITER_SYSTEM, call, dump, model_settings, parallel, read, story
from paired_reader import input_keys, pair, read_pairs
from write import released_recipes

class GroupedTrial:
    def __init__(self, directory, brief):
        self.work = directory.parents[2] / "tmp" / directory.name
        self.groups = read(directory / "prompts.json")
        self.prompts = {pid: prompt for group in self.groups.values() for pid, prompt in group.items()}
        self.group_for = {pid: name for name, group in self.groups.items() for pid in group}
        self.brief = brief

    def generate_group(self, arm, group, jobs, live):
        recipe = next(r for r in released_recipes() if r.get("brief") == MODE)
        source = self.work / arm / group
        settings = source / "models.json"
        models = read(settings) if settings.exists() else model_settings(recipe)
        dump(settings, models)
        dump(self.work / arm / "models.json", models)
        prompts = self.groups[group]
        if arm == "plain":
            def single(pid):
                message = f"{OPENING}\n\nWriting prompt\n{prompts[pid]}\n"
                return call(source / "work/generation" / f"{pid}.json", models["writer"],
                            message, WRITER_SYSTEM, story, live)
            result = parallel("Plain drafts", jobs, list(prompts), single)
        else:
            brief = self.brief if arm == "candidate" else MODE
            result = write_with_brief(prompts, source / "readings", source / "work",
                                      {**recipe, "brief": brief}, models, brief, jobs, live)
        dump(source / "finished.json", result)


    def assemble(self, arm):
        rows = {}
        for group, prompts in self.groups.items():
            stories = read(self.work / arm / group / "finished.json")
            if set(stories) != set(prompts) or set(stories) & set(rows):
                raise ValueError("Incomplete or duplicate group")
            rows.update(stories)
        dump(self.work / arm / "finished.json", rows)


    def generate(self, arm, jobs, live):
        for group in self.groups:
            self.generate_group(arm, group, jobs, live)
        self.assemble(arm)


    def compare(self, control, jobs, live):
        versions = {arm: read(self.work / arm / "finished.json") for arm in (control, "candidate")}
        folder = self.work / ("versus-" + control)
        payload, key = {}, {}
        for pid, prompt in self.prompts.items():
            payload[pid], key[pid] = pair(prompt, {arm: rows[pid] for arm, rows in versions.items()})
        dump(folder / "key.json", key)
        read_pairs(folder, input_keys(payload), payload, arms=("plain", "judge"), live=live, workers=jobs)

    def main(self):
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument("stage", choices=("released", "candidate", "plain", "versus-plain", "versus-released"))
        parser.add_argument("--group", choices=self.groups)
        parser.add_argument("--jobs", type=int, default=8)
        parser.add_argument("--replay", action="store_true")
        args = parser.parse_args()
        if args.stage.startswith("versus-"):
            self.compare(args.stage.removeprefix("versus-"), args.jobs, not args.replay)
        elif args.group:
            self.generate_group(args.stage, args.group, args.jobs, not args.replay)
        else:
            self.generate(args.stage, args.jobs, not args.replay)
