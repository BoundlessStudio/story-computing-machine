"""Read the first planner's original slates and collection in both orders."""
import argparse
from trial import PROMPTS, WORK
import manuscript_audit


def audit(arm, kind, jobs, live):
    manuscript_audit.audit(PROMPTS, WORK, arm, kind, jobs, live)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arm", choices=("released", "candidate"))
    parser.add_argument("kind", choices=("slates", "books"))
    parser.add_argument("--jobs", type=int, default=6)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    audit(args.arm, args.kind, args.jobs, not args.replay)

