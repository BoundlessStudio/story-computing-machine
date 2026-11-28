"""Regression cases for the trained reader, evidence replay and Writer selection."""

import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import field_reader as F
import top1
from rank_data import partition
from top1_sample import digest, dump


def marks(task):
    lines = []
    ranked = sorted(task["sides"])
    for n, c in enumerate(task["sides"], 1):
        lines.append(
            f"STORY g001 s{n:02d} rank={ranked.index(c) + 1} appeal=7 " + " ".join(f"{t}=3" for t in F.TRAITS)
        )
    return "\n".join(lines)


class ReadingTests(unittest.TestCase):
    def test_full_field_replay_and_tamper(self):
        payload = {"p": {"prompt": "A public prompt", "stories": {f"c{i}": f"Story {i}." for i in range(11)}}}
        hashes = {"p": {c: digest(s) for c, s in payload["p"]["stories"].items()}}
        counter = iter(range(100))

        def collect(path, tasks, message, settings):
            self.assertEqual(len(tasks), 1)
            (task,) = tasks
            dump(
                path,
                {
                    "tasks": tasks,
                    "models": [settings["model"]],
                    "raw": marks(task),
                    "request_id": f"id-{next(counter)}",
                    "request_sha256": digest(message),
                    "system_sha256": digest(settings["system_prompt"]),
                },
            )

        with tempfile.TemporaryDirectory() as tmp, patch.object(F, "collect", side_effect=collect):
            location = Path(tmp)
            live = F.run_field(payload, location, True, 1)
            self.assertEqual(F.replay_evidence(hashes, location), live)
            self.assertEqual(F.replay_evidence(hashes, location, payload), live)
            self.assertEqual(sum(len(v) == 2 for v in live["p"].values()), 4)
            changed = copy.deepcopy(payload)
            changed["p"]["stories"]["c0"] += "!"
            with self.assertRaises(ValueError):
                F.replay_evidence(hashes, location, changed)
            ballot = next((location / "field-ballots" / "stage-2").glob("batch-*.json"))
            row = top1.read(ballot)
            row["tasks"][0]["sides"].reverse()
            ballot.write_text(json.dumps(row), encoding="utf-8")
            with self.assertRaises(ValueError):
                F.replay_evidence(hashes, location)

    def test_incomplete_or_duplicate_ranks(self):
        task = {"pid": "p", "slot": 0, "order": 1, "sides": ["c1", "c2"]}
        raw = marks(task)
        self.assertEqual(len(next(iter(F.parse(raw, [task]).values()))), 2)
        for broken in (
            raw.splitlines()[0],
            raw.replace("rank=2", "rank=1"),
            raw.replace("payoff=3", "payoff=8"),
            raw + "\n" + raw,
        ):
            with self.assertRaises(ValueError):
                F.parse(broken, [task])

    def test_blind_assignment_ignores_insertion_order(self):
        stories = {"A": "One.", "B": "Two.", "C": "Two."}
        payload = {"prompt": "A prompt", "stories": stories}
        self.assertEqual(
            F.groups_for(payload, list(stories), 1), F.groups_for(payload, list(reversed(stories)), 1)
        )
        self.assertEqual(
            partition("s0-000138"),
            ("study", "tune", "sealed")[
                (int(digest("split 2026-11-26 s0-000138"), 16) % 100 >= 70)
                + (int(digest("split 2026-11-26 s0-000138"), 16) % 100 >= 85)
            ],
        )


try:
    import rank_eval as E
    import rank_policy as P
    import writer_judge as W
    from rank_model import FEATURES
except ModuleNotFoundError as exc:
    if exc.name not in ("numpy", "scipy", "sklearn", "threadpoolctl"):
        raise
    W = None


@unittest.skipIf(W is None, "Install the numeric inference dependencies to run the trained-model tests")
class PolicyTests(unittest.TestCase):
    def test_unqualified_duplicate_and_uncalibrated(self):
        model = {"type": "text-raw"}
        features = {"a": [2.0] + [0.0] * (len(FEATURES) - 1), "b": [1.0] + [0.0] * (len(FEATURES) - 1)}
        hist = {
            "a": [{"orders": [{"rank": 1, "follow": 4}] * 2}],
            "b": [{"orders": [{"rank": 2, "follow": 3}] * 2}],
        }
        cal = {"scale": 1.0, "threshold": 0.6}

        def result(h, hashes, cal=cal):
            return P.verdict(features, hashes, h, model, cal)

        keys = {"a": "1", "b": "2"}
        self.assertEqual(result(hist, keys)["recommended"], "a")
        self.assertIsNone(result(hist, keys, {"scale": 1.0, "threshold": None})["recommended"])
        self.assertIsNone(result(hist, {"a": "x", "b": "x"})["recommended"])
        self.assertIsNone(result(None, keys)["recommended"])
        disagreement = copy.deepcopy(hist)
        disagreement["a"][0]["orders"][1] = {"rank": 2, "follow": 2}
        self.assertIsNone(result(disagreement, keys)["recommended"])
        self.assertIsNone(P.apply_incumbent(result(hist, keys), "b", True)["recommended"])

    def test_ties_and_paired_denominators(self):
        def row(gold, x, y):
            return {
                "preferred": gold,
                "predictions": {
                    "x": {"choice": x, "recommended": None},
                    "y": {"choice": y, "recommended": y},
                },
            }

        records = [row("A", "A", "B"), row("B", "A", "B"), row(None, "A", "B")]
        summary = E.summarize(records, "x")
        self.assertEqual(
            (summary["forced"]["n"], summary["human_ties"], summary["abstained_on_ties"]), (2, 1, 1)
        )
        self.assertEqual(summary["accepted_decisive"]["n"], 0)
        self.assertEqual(E.paired(records, "x", "y")["exact_mcnemar_p"], 1)

    def test_frozen_scorer_replays_decisive_and_tied_human_votes(self):
        import contextlib
        import io

        records = [{"prompt_id": "p", "preferred": "a"}, {"prompt_id": "tie", "preferred": None}]
        values = {"a": [2.0] + [0.0] * (len(FEATURES) - 1), "b": [1.0] + [0.0] * (len(FEATURES) - 1)}
        vectors = {r["prompt_id"]: values for r in records}
        hashes = {p: {"a": "one", "b": "two"} for p in vectors}
        hist = {
            p: {c: [{"orders": [{"rank": i, "follow": 4}] * 2}] for i, c in enumerate(values, 1)}
            for p in vectors
        }
        baselines = {p: {a: {"choice": "b", "recommended": None} for a in top1.ARMS} for p in vectors}
        head = {"model": {"type": "text-raw"}, "calibration": {"scale": 1.0, "threshold": 0.6}}
        with tempfile.TemporaryDirectory() as temp:
            loc = Path(temp)
            dump(
                loc / "frozen.json", {"runtime_files": {}, "local": {"pair": head}, "reader": {"pair": head}}
            )
            with (
                patch.object(E, "ART", loc),
                patch.object(
                    E, "read_evidence", return_value=(records, hashes, hist, baselines, vectors, vectors)
                ),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                first = E.score_split("arena")
                self.assertEqual(first, E.score_split("arena"))
            self.assertEqual(first["readers"]["selected"]["accepted_decisive"]["correct"], 1)
            self.assertEqual(first["readers"]["selected"]["human_ties"], 1)
            self.assertEqual(first["accepted_paired"]["plain"]["first_only"], 1)

    def test_selection_joins_prompts_and_preserves_incumbents(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def paths(name):
                return root / name, root / (name + ".json")

            for run, slots in (("before", ["x", "y"]), ("after", ["z"])):
                (root / run / "stories").mkdir(parents=True)
                for slot in slots:
                    (root / run / "stories" / (slot + ".md")).write_text(run + slot, encoding="utf-8")

            def info(run):
                return {"run": run, "from": run}

            def slots(info):
                return {"p": "x", "q": "y"} if info["run"] == "before" else {"p": "z"}

            with (
                patch.object(W.V, "paths", side_effect=paths),
                patch.object(W.V, "run_info", side_effect=info),
                patch.object(W.V, "prompt_slots", side_effect=slots),
            ):
                args = ("before", "after", {"p": {"recommended": "a"}}, {"p": {"a": "after"}})
                W.select_run("active", *args, True)
                W.select_run("advice", *args, False)
                self.assertEqual((root / "active/stories/x.md").read_text(), "afterz")
                self.assertEqual((root / "active/stories/y.md").read_text(), "beforey")
                self.assertEqual((root / "advice/stories/x.md").read_text(), "beforex")
                with self.assertRaises(SystemExit):
                    W.select_run("active", *args, True)

    def test_editorial_metadata_and_filename_blinding(self):
        self.assertEqual(W.draft_text("---\nauthor: Writer B\n---\n# Draft A\n\nOnce."), "Once.")
        d1, _ = W.identify([("A", "Cold."), ("B", "Warm.")])
        d2, _ = W.identify([("different", "Warm."), ("else", "Cold.")])
        self.assertEqual(d1, d2)

    def test_writer_tuning_counts_agreement_once_per_prompt(self):
        from writer_tuning import summarize

        labels = {p: {"a": "new", "b": "old"} for p in ("change", "copy")}
        payload = {
            "change": {"stories": {"a": "After.", "b": "Before."}},
            "copy": {"stories": {"a": "Same.", "b": "Same."}},
        }
        judgments = {p: {"recommended": "a"} for p in labels}
        history = {
            "change": {
                "a": [{"orders": [dict.fromkeys(top1.TRAITS, 4)] * 2}],
                "b": [{"orders": [dict.fromkeys(top1.TRAITS, 3)] * 2}],
            },
        }
        baseline = {
            "change": {
                "judge": {"choice": "a", "reverse": "a"},
                "plain": {"choice": "a", "reverse": "b"},
            }
        }
        result = summarize(payload, labels, judgments, history, baseline, ("old", "new"))
        self.assertEqual(result["readers"]["judge"]["net_challenger_preference"], 0.5)
        low, high = result["readers"]["judge"]["net_exact95"]
        self.assertLess(low, 0)
        self.assertGreater(high, 0.5)
        self.assertEqual(result["readers"]["qualified"]["challenger"], 1)
        self.assertEqual(result["readers"]["both_readers"]["unresolved"], 2)
        self.assertEqual(result["traits"]["heart"]["challenger"], 1)
        self.assertTrue(result["per_prompt"]["copy"]["identical"])

    def test_reward_ensemble_and_frozen_threshold(self):
        from reward_trial import analyze

        base = {"choice": "b", "recommended": None}
        rows = [
            {
                "pid": p,
                "sides": ["a", "b"],
                "margins": {"literary": 3.0, "general": 1.0, "reader": -1.0},
                "preferred": gold,
                "follows": {"a": True, "b": False},
                "old": base,
                "plain": base,
            }
            for p, gold in (("p", "a"), ("q", None))
        ]
        with patch(
            "reward_trial.scale_fitted", side_effect=AssertionError("A holdout must not refit a scale")
        ):
            s, r = analyze(rows, ("literary", "general", "reader"), temperature=2.0, threshold=0.7)
        self.assertEqual(r[0]["predictions"]["challenger"]["margin"], 0.5)
        self.assertEqual(r[0]["predictions"]["challenger"]["recommended"], "a")
        self.assertEqual(s["challenger"]["accepted_decisive"]["n"], 1)
        self.assertEqual(s["challenger"]["human_ties"], 1)


if __name__ == "__main__":
    unittest.main()
