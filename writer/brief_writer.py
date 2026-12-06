"""Batch entry point for the released and historical Writer recipes."""
from premise_writer import MODE, REPAIR, write_with_brief as write_premise
from premise_writer import writing_brief as premise_brief
from prompt_review import MODE as PROMPT_GROUNDING
from alternate_writer import MODE as INDEPENDENT, write_alternatives
from collection_selector import MODE as COLLECTION


def writing_brief(arm):
    from planned_writer import EDITED, MODE as PLANNED

    return premise_brief(MODE if arm in (PLANNED, EDITED, PROMPT_GROUNDING, INDEPENDENT, COLLECTION) else arm)


def write_with_brief(prompts, directory, cache, recipe, models, arm, jobs, live=True):
    from planned_writer import EDITED, MODE as PLANNED, write_planned

    if arm == COLLECTION:
        from collection_writer import write_collection
        return write_collection(prompts, directory, cache, recipe, models, jobs, live)
    if arm == INDEPENDENT:
        return write_alternatives(prompts, directory, cache, recipe, models, jobs, live)
    if arm in (PLANNED, EDITED, PROMPT_GROUNDING):
        return write_planned(prompts, directory, cache, {**recipe, "brief": arm}, models, jobs, live)
    return write_premise(prompts, directory, cache, recipe, models, arm, jobs, live)
