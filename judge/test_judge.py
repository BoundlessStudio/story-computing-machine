"""Regression tests for the historical scoring, hand-off, and writer-selection bugs."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import codex
import contests as C
import versus as V


class JudgeTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="judge with spaces ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.instructions = self.root / "judge"
        self.instructions.mkdir()
        for name in ("judge-0.md", "judge-8.md", "reader-notes.md"):
            (self.instructions / name).write_bytes((Path(__file__).parent / name).read_bytes())
        for mod in (C, V):
            self.enterContext(patch.object(mod, "ROOT", self.root))
        self.enterContext(patch.object(C, "table", return_value=[
            {"id": "oak", "prompt": "An oak"}, {"id": "ash", "prompt": "An ash"}]))

    def key(self, name, ids):
        C.write_key(name, {"dealt": {}, "split": "tuning", "pairs": {
            slot: {"prompt id": pid, "winner": 1, "loser": 2, "readers_chose": "one"}
            for slot, pid in ids.items()}})
        work = C.folders(name)[0]
        (work / "answers").mkdir(parents=True)
        return work

    def writer(self, name, draw, slots, **props):
        work, held = V.paths(name)
        held.parent.mkdir(parents=True, exist_ok=True)
        held.write_text(json.dumps(dict(props, run=name, pairs=slots, **{"from": draw})))
        (work / "stories").mkdir(parents=True)
        for s in slots:
            (work / "stories" / (s + ".md")).write_text(f"{name}-{s}")

    def cmd(self, fn, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            fn(["test", fn.__name__, *args])
        return output.getvalue()

    def ballots(self, name, side, conf, follow):
        work, _ = V.paths(name)
        info = V.run_info(name)
        for reverse in (False, True):
            lines = []
            for p, rec in info["pairs"].items():
                first = rec["a is one in reading 1"] != reverse
                pick = "one" if (side == "a") == first else "two"
                trait = {"winner": pick, "loser": C.original_side(pick, True)}.get(follow, follow)
                lines += [f"PAIR {p} {pick} {conf}", f"CMP {p} heart=same" + (f" follow={trait}" if trait else "")]
            (work / "answers" / f"between-{1 + reverse}-01.md").write_text("\n".join(lines))

    def test_flipped_choice_and_traits(self):
        work = self.key("d", {"p001": "oak"})
        key = C.read_key("d")
        key["dealt"]["reader"] = {"flipped": True}
        C.write_key("d", key)
        (work / "answers/reader-01.md").write_text("CMP p001 follow=two heart=same laugh=one\nPAIR p001 two sure")
        self.assertEqual(C.answers("d", key, "reader"), {"p001": ("one", "sure")})
        output = self.cmd(C.three, "d", "--name", "reader")
        self.assertRegex(output, r"choice right\s+1 of\s+1")
        self.assertRegex(output, r"easier to follow: right\s+1 of\s+1")

    def test_solo_hand_and_ballot_validation(self):
        work = self.key("single", {"p001": "oak"})
        with patch.object(C, "story", side_effect=lambda _, r: f"Story {r}"):
            self.cmd(C.solo, "single", "--judge", "judge/reader-notes.md")
        hands = sorted((work / "handoffs").glob("*.txt"))
        self.assertEqual(len(hands), 2)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(codex.main(["codex", "--files", str(work / "handoffs/*.txt"), "--dry"]), 0)
        for hand in hands:
            message, form = codex.message(hand)
            self.assertIn("An oak", message)
            self.assertEqual(len(form), 1)
            path = work / "answers" / (hand.stem + ".md")
            side = form[0].split()[1]
            path.write_text(form[0])
            self.assertFalse(codex.complete(path, form))
            line = f"ONE {side} lost=0 drift=0 laugh=0 care={int(side.endswith('one'))} glad=7"
            path.write_text(line.replace("glad=7", "glad=11"))
            self.assertFalse(codex.complete(path, form))
            path.write_text(line)
            self.assertTrue(codex.complete(path, form))
        self.assertIn("1 right, 0 wrong, 0 level, 0 missing", self.cmd(C.solo_score, "single"))
        form = ["PAIR p001 <one or two> <sure, fairly or toss>", "CMP p001 follow=<one, two or same>"]
        for invalid in (form[0], "PAIR p001 one sure", "PAIR p001 one sure\nCMP p001 follow=ok",
                        "PAIR p001 one sure\nPAIR p001 two sure\nCMP p001 follow=one"):
            path.write_text(invalid)
            self.assertFalse(codex.complete(path, form))

    def test_cross_draw_selection_and_incomplete_readings(self):
        self.key("first", {"p001": "oak", "p002": "ash"})
        self.key("second", {"p001": "ash", "p002": "oak"})
        self.writer("a", "first", ["p001", "p002"], settled={"p001": True, "p002": False})
        self.writer("b", "second", ["p001"])
        self.cmd(V.between, "duel", "a", "b", "--judge", "judge/judge-8.md")
        row = next(iter(V.run_info("duel")["pairs"].values()))
        self.assertEqual((row["prompt id"], row["prompt"], row["prompt b"]), ("ash", "p002", "p001"))
        for n, (conf, trait, expected) in enumerate([("toss", "loser", False), ("sure", "", False),
                                                     ("sure", "loser", False), ("fairly", "same", True)]):
            self.ballots("duel", "b", conf, trait)
            self.assertIn(f"wins that stand: a 0, b {int(expected)}", self.cmd(V.between_score, "duel"))
            name = f"winner{n}"
            self.cmd(V.challenge, name, "duel", "--keep-settled")
            info = V.run_info(name)
            self.assertEqual(info["settled"], {"p001": True, "p002": expected})
            self.assertEqual((V.paths(name)[0] / "stories/p002.md").read_text(), "b-p001" if expected else "a-p002")
        self.cmd(V.pick, "picked", "duel")
        self.assertEqual((V.paths("picked")[0] / "stories/p002.md").read_text(), "b-p001")
        scored = V.paths("duel")[0] / "answers/between-2-01.md"
        scored.write_text(scored.read_text().splitlines()[0])
        self.cmd(V.pick, "partial-traits", "duel")
        partial = V.run_info("partial-traits")
        self.assertEqual(partial["wins"]["p002"]["b"], 1)
        self.assertFalse(partial["settled"]["p002"])
        (V.paths("duel")[0] / "answers/between-2-01.md").unlink()
        self.cmd(V.challenge, "unread", "duel", "--keep-settled")
        self.assertEqual(V.run_info("unread")["record"]["p002"]["status"], "missing ballot")
        with self.assertRaises(SystemExit):
            self.cmd(V.pick, "no", "duel")
        self.writer("c", "second", ["p002"])
        with self.assertRaises(SystemExit):
            self.cmd(V.between, "unrelated", "b", "c")

    def test_solo_comparison_joins_by_source(self):
        self.key("first", {"p001": "oak"})
        self.key("second", {"p002": "oak"})
        self.writer("a", "first", ["p001"])
        self.writer("b", "second", ["p002"])
        self.cmd(V.alone, "alone", "a", "b", "--judge", "judge/reader-notes.md")
        info = V.run_info("alone")
        work, held = V.paths("alone")
        self.assertEqual(len(list((work / "handoffs").glob("*.txt"))), 2)
        (work / "answers/alone-01.md").write_text("\n".join(f"ONE {s} glad=6" for s in info["stories"]))
        self.assertIn("a against b (1 prompts)", self.cmd(V.alone_score, "alone"))
        for desc in info["stories"].values():
            desc.pop("prompt id")
        held.write_text(json.dumps(info))
        self.assertIn("a against b (1 prompts)", self.cmd(V.alone_score, "alone"))

    def test_complete_round_robin_and_selection_retry(self):
        self.key("draw", {"p001": "oak"})
        for name in ("a", "b", "c"):
            self.writer(name, "draw", ["p001"])
        for pair in ("ab", "ac", "bc"):
            self.cmd(V.between, pair, pair[0], pair[1])
            self.ballots(pair, "a", "sure", "")
        with self.assertRaises(SystemExit):
            self.cmd(V.pick, "incomplete", "ab", "ac")
        with patch.object(V.os, "link", side_effect=OSError("interrupted after publishing stories")):
            with self.assertRaises(OSError):
                self.cmd(V.pick, "winner", "ab", "ac", "bc")
        self.assertFalse(V.paths("winner")[1].exists())
        self.cmd(V.pick, "winner", "ab", "ac", "bc")
        result = V.run_info("winner")
        self.assertEqual(result["chosen"]["p001"], "a")
        self.assertTrue(result["settled"]["p001"])


if __name__ == "__main__":
    unittest.main()
