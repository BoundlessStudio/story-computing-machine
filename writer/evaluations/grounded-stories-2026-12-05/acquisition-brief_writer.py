"""Batch entry point for the released and historical Writer recipes."""
from premise_writer import MODE, REPAIR, write_with_brief as write_premise
from premise_writer import writing_brief as premise_brief


def writing_brief(arm):
    from planned_writer import EDITED, MODE as PLANNED

    return premise_brief(MODE if arm in (PLANNED, EDITED) else arm)


def write_with_brief(prompts, directory, cache, recipe, models, arm, jobs, live=True):
    from planned_writer import EDITED, MODE as PLANNED, write_planned

    if arm in (PLANNED, EDITED):
        return write_planned(prompts, directory, cache, {**recipe, "brief": arm}, models, jobs, live)
    return write_premise(prompts, directory, cache, recipe, models, arm, jobs, live)
