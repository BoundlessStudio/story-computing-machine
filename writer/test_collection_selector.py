import json
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from itertools import combinations
from pathlib import Path
from threading import Event
from unittest.mock import patch

from collection_selector import choose, parse_overlaps, prompt_key, select
from collection_quality import choose as choose_with_quality
from engine import dump
from winner_history import with_history


class CollectionSelectionTests(unittest.TestCase):
    def test_narrow_rule_preserves_an_isolated_resemblance_and_uses_whole_slate_votes(self):
        cards = {k: {"failure": ""} for k in ("d1", "d2", "d3")}
        hits = {"d1": [{"level": "familiar"}], "d2": [], "d3": [{"level": "familiar"}]}
        votes = {("plain", "p", slot, order): {"candidate": k, "eligible": True}
                 for slot, k in enumerate(("d1", "d3", "d3")) for order in (1, 2)}
        self.assertEqual(choose_with_quality("p", cards, hits, votes, "d1"), "d1")
        hits["d1"] = [{"level": "close"}]
        self.assertEqual(choose_with_quality("p", cards, hits, votes, "d1"), "d3")

    def test_quality_decides_between_distinct_faithful_alternatives(self):
        cards = {d: {"failure": ""} for d in ("d1", "d2", "d3", "d4")}
        cards["d4"]["failure"] = "The promised letter is never written."
        overlaps = {"d1": [{"level": "close"}], "d2": [], "d3": [], "d4": []}
        votes = {("plain", "p", slot, order): {"candidate": b, "eligible": True}
                 for slot, (a, b) in enumerate(combinations(sorted(cards), 2)) for order in (1, 2)}
        self.assertEqual(choose("p", cards, overlaps, votes, "d1"), "d3")
        overlaps["d1"] = []
        self.assertEqual(choose("p", cards, overlaps, votes, "d1"), "d1")

    def test_unknown_and_duplicate_history_references_are_rejected(self):
        overlap = {"shelf": "H01", "level": "close", "reason": "Both reopen the same forgotten passage."}
        for hits in ([{**overlap, "shelf": "H04"}], [overlap, overlap]):
            with self.assertRaises(ValueError):
                parse_overlaps(json.dumps({"M01": hits}), ["M01"], ["H01"])

    def test_selection_sees_actual_preceding_winners_and_excludes_its_own_prompt(self):
        seen = []

        def reading(prompt, cards, history, *args):
            seen.append([row["card"]["action"] for row in history])
            return {"d1": [{"level": "close"}], "d2": []}

        fields = {p: {"prompt": p, "stories": {"d1": "Initial " + p, "d2": "Chosen " + p}} for p in ("A", "B")}
        cards = {(p, k): {"failure": "", "action": t} for p, row in fields.items() for k, t in row["stories"].items()}
        shelf = [{"key": prompt_key("A"), "card": {"action": "old A"}},
                 {"key": prompt_key("Z"), "card": {"action": "old Z"}}]
        with tempfile.TemporaryDirectory() as tmp, patch("collection_selector.overlaps", side_effect=reading):
            result, entries = select(fields, {"A": "d1", "B": "d1"}, cards, {}, shelf,
                                     Path(tmp), {"reader": {}}, False)
        self.assertEqual(seen, [["old Z"], ["old Z", "Chosen A"]])
        self.assertEqual(result, {"A": "Chosen A", "B": "Chosen B"})
        self.assertEqual([row["prompt"] for row in entries], ["A", "B"])

    def test_committed_pick_recovers_after_interrupted_checkpoint_and_replays_without_database(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            starter, db = base / "starter.json", base / "history.sqlite3"
            dump(starter, [])
            seen = []

            def decide(shelf, evidence):
                seen.append([r["key"] for r in shelf])
                return {"p": "Winner"}, [{"key": "p", "card": {}}], evidence

            with patch("winner_history.STARTER", starter), patch("winner_history.database_path", return_value=db):
                with patch("winner_history.dump", side_effect=OSError("interrupted")), self.assertRaises(OSError):
                    with_history(base / "run", "same input", decide, True)
                with_history(base / "run", "same input", decide, True)
                with_history(base / "next", "next input", decide, True)
            with patch("winner_history.database_path", side_effect=AssertionError("offline opened history")):
                with_history(base / "run", "same input", decide, False)
                with self.assertRaises(ValueError):
                    with_history(base / "run", "other input", decide, False)
            self.assertEqual(seen, [[], [], ["p"], []])
            with closing(sqlite3.connect(db)) as connection:
                self.assertEqual(connection.execute("SELECT count(*) FROM winners").fetchone(), (1,))

    def test_concurrent_choices_see_the_committed_winner(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            starter = base / "starter.json"
            dump(starter, [])
            started, release = Event(), Event()
            seen = []

            def first(shelf, evidence):
                started.set()
                self.assertTrue(release.wait(5))
                return {}, [{"key": "first"}], evidence

            def second(shelf, evidence):
                seen.extend(r["key"] for r in shelf)
                return {}, [{"key": "second"}], evidence

            with (patch("winner_history.STARTER", starter),
                  patch("winner_history.database_path", return_value=base / "db"),
                  ThreadPoolExecutor(2) as pool):
                one = pool.submit(with_history, base / "one", "a", first, True)
                self.assertTrue(started.wait(5))
                two = pool.submit(with_history, base / "two", "b", second, True)
                release.set()
                one.result()
                two.result()
            self.assertEqual(seen, ["first"])

    def test_empty_start_uses_only_published_winners(self):
        seen = []
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            def decide(shelf, evidence):
                seen.append([row["key"] for row in shelf])
                return {}, [{"key": "new"}], evidence

            with (patch("winner_history.database_path", return_value=root / "db"),
                  patch("winner_history.STARTER", root / "absent")):
                with_history(root / "one", "one", decide, True, use_starter=False)
                with_history(root / "two", "two", decide, True, use_starter=False)
            self.assertEqual(seen, [[], ["new"]])
