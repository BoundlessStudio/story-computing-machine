# Combining complete-field and bracket rankings

The first frozen complete-field model and the plain bracket both retrieved 82 vote winners on 240 independent threads. Test whether the bracket elimination rounds supply information that the trained field model missed. Keep this trial confined to fields of at least three stories.

On the original 192 tuning fields, convert each candidate's trained field score to its within-field percentile, awarding half credit for ties. Do the same with its round of elimination in each incumbent reader's bracket, placing the champion one round above the last elimination. Average the two bracket percentiles. Try bracket weights of 0, 0.25, 0.50, 0.75 and 1 against the trained field percentile. Break fused-score ties with the trained score and then the seeded content hash. Select on exact first place, then reciprocal rank, then smaller bracket weight.

Advance only if fusion adds at least three correct fields over the strongest standalone tuning result and is at least as accurate in three of five predetermined prompt folds. The previously reported 240 fields can supply a diagnostic after this decision. Confirmation of an advancing policy requires a new seed-drawn sample of 240 fields from unopened Reddit shard 4 with the same eligibility and duplication exclusions. Freeze before opening the shard. Keep every counted ballot and per-prompt ranking.
