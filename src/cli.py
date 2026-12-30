"""CLI for the cover-only resubmit gate.

Usage: python3 src/cli.py input.json
Input JSON: {"changes": [...], "current_score": 80, "candidate_score": 85,
             "rounds_left": 2}  (scores/rounds optional)
"""
import json
import os
import sys

_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from src.core import evaluate_resubmit  # noqa: E402

EXIT_CODES = {
    "allowed_cover_only": 0,
    "blocked_scope_creep": 1,
    "blocked_not_better": 1,
    "blocked_no_rounds_left": 2,
    "no_change": 2,
}


def main(argv):
    if len(argv) < 2:
        print("usage: python3 src/cli.py input.json", file=sys.stderr)
        return 2
    with open(argv[1], "r", encoding="utf-8") as fh:
        payload = json.load(fh)
    result = evaluate_resubmit(
        payload.get("changes", []),
        current_score=payload.get("current_score"),
        candidate_score=payload.get("candidate_score"),
        rounds_left=payload.get("rounds_left", 1),
    )
    print(json.dumps(result, indent=2, sort_keys=True))
    return EXIT_CODES[result["verdict"]]


if __name__ == "__main__":
    sys.exit(main(sys.argv))
