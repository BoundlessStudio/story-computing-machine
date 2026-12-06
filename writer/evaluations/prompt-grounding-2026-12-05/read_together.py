"""Compare each slate and each complete group of winners anonymously."""
import argparse
from trial import GROUP_FOR, PROMPTS, WORK
import manuscript_audit


def audit(arm, kind, jobs, live):
    manuscript_audit.audit(PROMPTS, WORK, arm, kind, jobs, live, GROUP_FOR, check_setups=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arm", choices=("released", "candidate"))
    parser.add_argument("kind", choices=("slates", "books"))
    parser.add_argument("--jobs", type=int, default=6)
    args = parser.parse_args()
    audit(args.arm, args.kind, args.jobs, True)
