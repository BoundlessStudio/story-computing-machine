"""Run, replay or compare this trial's fixed groups of manuscripts."""
import sys
from pathlib import Path

ART = Path(__file__).resolve().parent
sys.path.insert(0, str(ART.parents[1]))
from grouped_trial import GroupedTrial
from planned_writer import EDITED as MODE

study = GroupedTrial(ART, MODE)
WORK, GROUPS, GROUP_FOR, PROMPTS = study.work, study.groups, study.group_for, study.prompts
generate, assemble, compare = study.generate, study.assemble, study.compare

if __name__ == "__main__":
    study.main()
