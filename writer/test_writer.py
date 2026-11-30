import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from brief_writer import MODE, write_with_brief, writing_brief
from compare import archive, archived, read_comparison
from flow import initial_picks, judge_challenge, observations
from write import main, run_lock, write


class WriterTests(unittest.TestCase):
    def test_tagged_message_stdin_and_prompt_file_reach_the_released_writer(self):
        premise = "Where did Tuesday go?\n\n“Check the café,” said June."
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch("write.RUNS", Path(tmp) / "runs"),
            patch("write.model_settings", return_value={}) as settings,
            patch("write.write_with_brief", return_value={"prompt": "June found it."}) as draft,
            redirect_stdout(io.StringIO()) as output,
        ):
            prompt_file = Path(tmp) / "input.md"
            prompt_file.write_bytes((premise + "\n").encode("utf-8"))
            main(["[WP] " + premise])
            with patch("sys.stdin", io.StringIO("[WP]\r\n" + premise.replace("\n", "\r\n"))):
                main(["-"])
            main(["--prompt", str(prompt_file)])
            main(["[WP] Where did Wednesday go?"])
            first, piped, file_run, changed = map(Path, output.getvalue().splitlines())
            self.assertEqual(first, piped)
            self.assertEqual(first, file_run)
            self.assertNotEqual(first, changed)
            self.assertEqual(first.read_text(encoding="utf-8"), "June found it.\n")
            self.assertEqual((first.parent / "prompt.md").read_bytes(), (premise + "\n").encode("utf-8"))
            self.assertEqual(draft.call_args_list[0].args[0], {"prompt": premise})
            self.assertEqual([call.kwargs["live"] for call in draft.call_args_list], [True, False, False, True])
            self.assertEqual(settings.call_count, 2)

            # The existing file command passes its complete contents to the Writer.
            prompt_file.write_text("[WP] " + premise, encoding="utf-8")
            chosen = Path(tmp) / "chosen"
            main(["--prompt", str(prompt_file), "--out", str(chosen)])
            self.assertEqual(draft.call_args.args[0], {"prompt": "[WP] " + premise})
            self.assertTrue((chosen / "story.md").is_file())

    def test_discussion_and_empty_tags_do_not_start_runs(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch("write.RUNS", Path(tmp) / "runs"),
            patch("write.write") as writer,
            redirect_stderr(io.StringIO()),
        ):
            for message in ("Should we use [WP]?", "> [WP] An example.", "[WP]  \n"):
                with self.subTest(message=message), self.assertRaises(SystemExit) as error:
                    main([message])
                self.assertEqual(error.exception.code, 2)
            writer.assert_not_called()
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_second_start_reports_active_run_and_can_retry_after_interruption(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stderr(io.StringIO()) as errors:
            out = Path(tmp) / "run"
            args = ["[WP] A premise.", "--out", str(out)]
            with self.assertRaisesRegex(RuntimeError, "interrupted"), run_lock(out):
                with patch("write.write") as duplicate, self.assertRaises(SystemExit) as error:
                    main(args)
                self.assertEqual(error.exception.code, 1)
                self.assertIn("already running", errors.getvalue())
                duplicate.assert_not_called()
                raise RuntimeError("interrupted")
            with patch("write.write", return_value=out / "story.md") as retry, redirect_stdout(io.StringIO()):
                main(args)
            retry.assert_called_once_with("A premise.", out, 6)

    def test_new_output_uses_released_brief_and_prior_output_resumes_its_recipe(self):
        previous = {"mode": "causal-repair"}
        active = {**previous, "brief": MODE}
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch("write.model_settings", return_value={}),
            patch("write.write_versions", return_value={"causal-repair": {"prompt": "Earlier story."}}) as old_run,
            patch("write.write_with_brief", return_value={"prompt": "New story."}) as new_run,
        ):
            old_out = Path(tmp) / "existing"
            with patch("write.released_recipes", return_value=[previous]):
                write("Same prompt.", old_out, 1)
            with patch("write.released_recipes", return_value=[active, previous]):
                self.assertEqual(write("Same prompt.", old_out, 1).read_text().strip(), "Earlier story.")
                fresh = write("Same prompt.", Path(tmp) / "fresh", 1)
                self.assertEqual(fresh.read_text().strip(), "New story.")
            self.assertEqual(old_run.call_count, 2)
            self.assertEqual(new_run.call_count, 1)

    def test_all_five_drafts_receive_the_assigned_brief(self):
        messages = []

        def generate(path, model, message, system, parse, live):
            messages.append(message)
            return path.stem

        def ballot(fields, directory, *args):
            sides = fields["p"]["stories"]
            pick = "d5" if "d5" in sides else next(iter(sides))
            return {("plain", "p", 0, n): {"candidate": pick, "eligible": pick == "d5"} for n in (1, 2)}

        notes = {"p": {"reader": [{"lost": []}], "checker": [{"clash": []}]}}
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch("brief_writer.call", side_effect=generate),
            patch("brief_writer.pair_ballots", side_effect=ballot),
            patch("brief_writer.inspect", return_value=notes),
        ):
            out = Path(tmp)
            recipe = {"initial_drafts": 3, "max_drafts": 5, "reader_provider": "astra"}
            result = write_with_brief({"p": "A prompt."}, out, out, recipe, {"writer": {}}, MODE, 1)
        self.assertEqual(result, {"p": "p-draft-5"})
        self.assertEqual(len(messages), 5)
        for message in messages:
            self.assertIn(writing_brief(MODE), message)
            self.assertNotIn(writing_brief("current"), message)

    def test_selection_needs_two_eligible_votes_to_replace(self):
        win = {"candidate": "d4", "eligible": True}
        toss = {"candidate": "d4", "eligible": False}
        self.assertEqual(judge_challenge("d2", "d4", win, toss), ("d2", False))
        self.assertEqual(judge_challenge("d2", "d4", win, win), ("d4", True))
        with self.assertRaises(ValueError):
            judge_challenge("d2", "d4", {**win, "candidate": "d5"}, win)

        roster = {"p": {"d1": "A", "d2": "B", "d3": "C"}}
        votes = {("plain", "p", i // 2, i % 2 + 1): {"candidate": "d2", "eligible": True} for i in range(4)}
        self.assertTrue(initial_picks(roster, votes)["p"]["settled"])
        votes["plain", "p", 1, 2]["eligible"] = False
        self.assertFalse(initial_picks(roster, votes)["p"]["settled"])

    def test_observations_validate_ids_and_types(self):
        self.assertEqual(
            observations('{"s001":{"clash":[]}}', {"s001": "p"}, "checker"), {"p": {"clash": []}}
        )
        for wrong in ('{"bad":{"clash":[]}}', '{"s001":{"clash":"a place"}}', '{"s001":{"clash":[null]}}'):
            with self.assertRaises(ValueError):
                observations(wrong, {"s001": "p"}, "checker")

    def test_identical_drafts_are_neutral_and_replay_without_model_calls(self):
        versions = {"current": {"p": "Same story."}, "payoff": {"p": "Same story."}}
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            archive(directory, versions)
            self.assertEqual(archived(directory), versions)
            with (
                patch("compare.file_digest", return_value="frozen"),
                patch("compare.load_release", return_value={}),
                patch("compare.judge", side_effect=AssertionError("Identical drafts need no new reading")),
            ):
                result = read_comparison(
                    {"p": "A prompt"},
                    versions,
                    "payoff",
                    {"judge_release": "x", "judge_release_sha256": "frozen"},
                    directory / "test",
                    1,
                    False,
                )
            self.assertEqual(result["readers"]["plain"]["unresolved"], 1)
            self.assertEqual(result["seven_question_traits"]["follow"]["unresolved"], 1)


if __name__ == "__main__":
    unittest.main()
