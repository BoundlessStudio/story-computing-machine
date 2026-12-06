"""Package or replay the revised planner trial with the matched-trial evaluator."""
import runpy
from pathlib import Path


if __name__ == "__main__":
    shared = Path(__file__).resolve().parents[1] / "distinct-stories-2026-12-05" / "results.py"
    runpy.run_path(str(shared), run_name="__main__")
