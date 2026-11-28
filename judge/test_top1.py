import copy
import contextlib
import io
import tempfile
import unittest
from pathlib import Path

import top1 as T
from top1_sample import corpus


def ballot(i, choice, arm, strong=True):
    name = f"p{i:03d}"
    cmp = f"CMP {name} " + " ".join(f"{q}={choice}" for q in T.TRAITS) + "\n"
    return (cmp if arm == "judge" else "") + f"PAIR {name} {choice} {'sure' if strong else 'toss'}"


class TournamentTest(unittest.TestCase):
    def test_pre_edit_prompt(self):
        self.assertEqual(corpus.prompt_body("Edit the future using a red pencil.\n\nEDIT: My favourite reply won."),
                         ("Edit the future using a red pencil.", ["marked edit and following text"]))
        self.assertEqual(corpus.prompt_body("[deleted]"), ("", ["removal marker"]))

    def test_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            prompts, payload = [], {}
            for n in (3, 4, 5, 8, 9):
                pid = str(n)
                ids = [f"c{i}" for i in range(1, n + 1)]
                field = [{"id": c, "rank": i, "votes": n - i + 20, "sha256": T.digest(c)} for i, c in enumerate(ids, 1)]
                prompts.append({"prompt_id": pid, "bracket": list(reversed(ids)), "candidates": field, "prompt_sha256": T.digest(pid)})
                payload[pid] = {"prompt": pid, "stories": {c: c for c in ids}}
            manifest = {"prompts": prompts}
            settings = {"model": T.MODEL, "system_prompt": "system", "readers": {arm: arm for arm in T.ARMS}}
            T.dump(root / "manifest.json", manifest)
            T.dump(root / "reader-settings.json", settings)
            T.dump(root / "payload.json", payload)
            state = T.initial_state(manifest)
            r = total = 0
            while (tasks := T.matches(state, r + 1)):
                r += 1
                folder = root / "ballots" / f"round-{r}"
                for i, batch in enumerate(T.batches(tasks, payload)):
                    lines = []
                    for j, t in enumerate(batch, 1):
                        a, b = t["sides"]
                        champ = min(a,b) if t["arm"] == "judge" else max(a,b)
                        # Only the largest field's judge winner has an unconfirmed win.
                        strong = not (t["arm"] == "judge" and t["pid"] == "9" and champ == "c1" and r == 2)
                        lines.append(ballot(j, "one" if a == champ else "two", t["arm"], strong))
                    arm = batch[0]["arm"]
                    T.dump(folder / f"batch-{i:03d}.json", {"tasks": batch, "raw": "\n".join(lines),
                           "request_id": f"round-{r}-batch-{i}",
                           "models": [T.MODEL], "system_sha256": T.digest("system"),
                           "request_sha256": T.digest(T.request_text(arm, batch, payload))})
                votes = T.votes_from_files(folder, tasks, settings, payload)
                total += len(votes)
                state, _ = T.advance(state, tasks, votes)
            self.assertEqual(total, 4 * sum(len(p["bracket"]) - 1 for p in prompts))
            with contextlib.redirect_stdout(io.StringIO()):
                res = T.evaluate(root, root / "payload.json", False, 1)
                replay = T.evaluate(root, None, False, 1)
            self.assertEqual(res["paired"]["judge_only"], 5)
            self.assertEqual(res["readers"]["judge"]["confirmed_correct"], 4)
            self.assertEqual(res["exact_mcnemar_p"], 0.0625)
            self.assertEqual(replay, res)
            # A changed display map or lost batch must invalidate replay.
            path = next((root / "ballots/round-1").glob("batch-*.json"))
            data = T.read(path)
            broken = copy.deepcopy(data)
            broken["tasks"][0]["sides"].reverse()
            path.unlink()
            with self.assertRaises(ValueError):
                T.evaluate(root, None, False, 1)
            T.dump(path, broken)
            with self.assertRaises(ValueError):
                T.evaluate(root, None, False, 1)

    def test_bad_ballots(self):
        for raw in (ballot(1, "one", "plain"), ballot(2, "one", "judge"),
                    ballot(1, "one", "judge") + "\nPAIR p001 one sure",
                    ballot(1, "two", "judge").replace(" follow=two", "")):
            with self.assertRaises(ValueError):
                T.parse(raw, 1, "judge")
