import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.core import classify_change, evaluate_resubmit  # noqa: E402

CLI = ROOT / "src" / "cli.py"


class ClassifyChangeTest(unittest.TestCase):
    def test_cover_marker(self):
        self.assertEqual(classify_change("assets/cover.png"), "cover")

    def test_og_image_marker(self):
        self.assertEqual(classify_change("assets/og-image.png"), "cover")

    def test_thumbnail_case_insensitive(self):
        self.assertEqual(classify_change("art/Thumbnail.PNG"), "cover")

    def test_preview_image_marker(self):
        self.assertEqual(classify_change("media/preview_image.webp"), "cover")

    def test_code_suffix(self):
        self.assertEqual(classify_change("scripts/main.js"), "gameplay")

    def test_game_dir(self):
        self.assertEqual(classify_change("game/engine.wasm"), "gameplay")

    def test_src_dir(self):
        self.assertEqual(classify_change("src/util.py"), "gameplay")

    def test_other(self):
        self.assertEqual(classify_change("docs/readme.md"), "other")


class EvaluateResubmitTest(unittest.TestCase):
    def test_empty_changes(self):
        r = evaluate_resubmit([])
        self.assertEqual(r["verdict"], "no_change")
        self.assertEqual(r["next_step"], "nothing_to_resubmit")

    def test_scope_creep_blocked(self):
        r = evaluate_resubmit(["assets/cover.png", "src/main.py"])
        self.assertEqual(r["verdict"], "blocked_scope_creep")
        self.assertEqual(r["non_cover_changes"], ["src/main.py"])

    def test_no_rounds_left(self):
        r = evaluate_resubmit(["assets/cover.png"], rounds_left=0)
        self.assertEqual(r["verdict"], "blocked_no_rounds_left")
        self.assertEqual(r["next_step"], "keep_current_entry")

    def test_not_better_blocked(self):
        r = evaluate_resubmit(["assets/cover.png"],
                              current_score=80, candidate_score=80)
        self.assertEqual(r["verdict"], "blocked_not_better")

    def test_allowed_clean(self):
        r = evaluate_resubmit(["assets/cover.png"],
                              current_score=80, candidate_score=85,
                              rounds_left=2)
        self.assertEqual(r["verdict"], "allowed_cover_only")
        self.assertEqual(r["warnings"], [])

    def test_final_round_warning(self):
        r = evaluate_resubmit(["assets/cover.png"],
                              current_score=80, candidate_score=90,
                              rounds_left=1)
        self.assertIn("final_round_risk", r["warnings"])

    def test_unverified_warning(self):
        r = evaluate_resubmit(["assets/cover.png"])
        self.assertIn("improvement_unverified", r["warnings"])


class CliTest(unittest.TestCase):
    def run_cli(self, payload):
        with tempfile.NamedTemporaryFile("w", suffix=".json",
                                         delete=False) as fh:
            json.dump(payload, fh)
            path = fh.name
        try:
            return subprocess.run([sys.executable, str(CLI), path],
                                  capture_output=True, text=True)
        finally:
            Path(path).unlink(missing_ok=True)

    def test_cli_allowed_exit_zero(self):
        proc = self.run_cli({"changes": ["assets/cover.png"],
                             "current_score": 80, "candidate_score": 85,
                             "rounds_left": 2})
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(json.loads(proc.stdout)["verdict"],
                         "allowed_cover_only")

    def test_cli_blocked_exit_one(self):
        proc = self.run_cli({"changes": ["src/main.py"]})
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(json.loads(proc.stdout)["verdict"],
                         "blocked_scope_creep")

    def test_cli_no_change_exit_two(self):
        proc = self.run_cli({"changes": []})
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(json.loads(proc.stdout)["verdict"], "no_change")

    def test_cli_json_shape(self):
        proc = self.run_cli({"changes": ["assets/cover.png"],
                             "current_score": 80, "candidate_score": 85,
                             "rounds_left": 2})
        data = json.loads(proc.stdout)
        self.assertEqual(sorted(data),
                         ["cover_changes", "next_step", "non_cover_changes",
                          "verdict", "warnings"])
        self.assertTrue(proc.stdout.strip().startswith("{"))


if __name__ == "__main__":
    unittest.main()
