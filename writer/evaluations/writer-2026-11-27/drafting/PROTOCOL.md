# Testing prompt-specific stakes in a first draft

The first three drafts on 80 development prompts contained the word “water” 209 times at the story level and a form of “flood” 88 times. The 80 prompts contained neither term. This supplementary test measures whether grounding the stakes in each particular premise reduces that repetition and improves the first draft that readers see.

Replace only the sentence in the incumbent brief about real danger, cost and a household errand. Use the new sentence about stakes that grow out of what makes the prompt distinctive and the characters' choices. Match it against the saved first draft written with the original brief on the same prompt. Use the same GPT-6.2 Sol configuration. In each existing study cohort take 40 prompts ordered by `draw("premise-stakes", prompt_id)`. Fix the wording and sample before collecting any readings of the new brief.

Use the active Judge and plain reader in both orders, with the same prompt-level preference outcome as the revision test. Also count stories and prompts containing `\bwater\b`, `\briver\b` and `\bflood\w*\b`, using case-insensitive matching. These are word counts at the story level and can include incidental details. This trial covers the first-draft instruction. The end-to-end revision test governs the active Writer release.
