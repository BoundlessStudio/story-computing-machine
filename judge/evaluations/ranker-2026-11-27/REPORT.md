# Evaluating the Judge for the Writer

The active Judge uses the seven-question reader for first place in fields of three or more drafts. It retrieved **171/480 (35.6%)** Reddit winners across two independent holdouts, compared with **158/480 (32.9%)** for the plain reader. For Writer pairs, the original frozen policy matched **99/157 (63.1%)** decisive human votes and was correct on **34/49 (69.4%)** qualified choices. [Active release](active-field-release.json) · [Field comparison](field-fusion/incumbent-evidence.json) · [Writer validation](arena-pooled/metrics.json)

## Original frozen release

| Population | Frozen Judge | Seven-question reader | Plain reader | Standalone text model |
|---|---:|---:|---:|---:|
| All stories in a Reddit thread | 82/240 (34.2%) | 85/240 (35.4%) | 82/240 (34.2%) | 66/240 (27.5%) |
| Reddit first place and runner-up alone | 154/240 (64.2%) | 154/240 (64.2%) | 156/240 (65.0%) | 140/240 (58.3%) |
| Reddit pairs matched for posting time and vote gap | 154/194 (79.4%) | 154/194 (79.4%) | 156/194 (80.4%) | 118/194 (60.8%) |
| Generated fiction, first human cohort | 48/79 (60.8%) | 48/79 (60.8%) | 48/79 (60.8%) | 41/79 (51.9%) |
| Generated fiction, second human cohort | 51/78 (65.4%) | 51/78 (65.4%) | 53/78 (67.9%) | 39/78 (50.0%) |
| Generated fiction, both cohorts | 99/157 (63.1%) | 99/157 (63.1%) | 101/157 (64.3%) | 80/157 (51.0%) |

On complete threads the Judge and plain reader were both correct on 58, only the Judge on 24, only the plain reader on 24, and neither on 134. The difference was +0.0 percentage points (paired bootstrap 95% interval -5.4 to +5.8, exact McNemar p = 1). The Judge's own 95% Wilson interval was 28.5–40.4%. Uniform random selection averaged 18.7% on these fields. The Judge put the winner in its first two positions 145 times and its mean reciprocal rank was 0.566. [Per-prompt rankings](confirm/predictions.json) · [Field results and strata](confirm/metrics.json)

The first-place reply arrived earliest on 158 of the 240 threads. The standalone runner-up comparison reads each pair again. The matched comparison draws a pair whose stronger story had at least 10 votes, at least 1.5 times its competitor's vote count, and at most one hour of arrival advantage. A prompt can appear in both views. [Sample checks](sample-verification.json) · [Matched pair keys](confirm/matched/manifest.json)


## Choosing the whole-field selector

| Complete Reddit threads | Seven-question reader | Plain reader | Trained ranking | Combined ranking |
|---|---:|---:|---:|---:|
| Tuning, 192 prompts | 63 | 64 | 72 | 75 |
| First holdout, 240 prompts | 85 | 82 | 82 | 84 |
| Second holdout, 240 prompts | 86 | 76 | 81 | 85 |
| Across the two holdouts, 480 prompts | **171** | 158 | 163 | 169 |

The combined ranking gave equal weight to the trained percentile and the average elimination percentile of the two reader brackets. Its tuning improvement qualified it for the second test. On the fresh 240 prompts and 2,189 stories it led the plain reader by nine winners (paired 95% interval −0.8 to +8.3 percentage points) and fell one winner short of the seven-question reader. This missed the criterion fixed before the new shard was opened. The exploratory 0.75 weight picked 87 winners on the second holdout and scored 65 on tuning. The confirmation uses the weight selected on tuning. [Confirmation protocol](FIELD-CONFIRMATION.md) · [Paired metrics](field-fusion/confirm-fusion/metrics.json) · [Per-prompt rankings](field-fusion/confirm-fusion/predictions.json)

The original seven-question bracket led the other fixed selectors on both holdouts. Its pooled lead over the plain reader was 2.7 percentage points (paired 95% interval +0.4 to +5.0, exact McNemar p = 0.035). The lead over the trained model was 1.7 points (−2.3 to +5.6). The active release uses this bracket for the first choice and the trained order below it. The pooled comparison describes the two completed tests used to choose the release. [Paired results](field-fusion/incumbent-evidence.json) · [Second holdout reader ballots](astra/confirm-fusion/ballots) · [Second holdout story ratings](astra/confirm-fusion/field-ballots)

## When the Judge recommends a draft

| Population | Correct among qualified choices | Coverage of decisive prompts | 95% Wilson interval |
|---|---:|---:|---:|
| All stories in a Reddit thread | 0 qualified | 0.0% | — |
| Reddit first place and runner-up alone | 76/104 (73.1%) | 43.3% | 63.8–80.7% |
| Reddit pairs matched for posting time and vote gap | 86/96 (89.6%) | 49.5% | 81.9–94.2% |
| Generated fiction, first human cohort | 17/26 (65.4%) | 32.9% | 46.2–80.6% |
| Generated fiction, second human cohort | 17/23 (73.9%) | 29.5% | 53.5–87.5% |
| Generated fiction, both cohorts | 34/49 (69.4%) | 31.2% | 55.5–80.5% |

The human cohorts comprised 157 decisive votes and 51 ties or both-bad votes from distinct prompts and voting sessions. On the latter the policy abstained 36 times. The plain reader matched 101/157 (64.3%) of the decisive votes. Each question had one public voter. [First human cohort](arena/metrics.json) · [Independent replication](arena-replication/metrics.json) · [Public source](https://huggingface.co/datasets/lmarena-ai/arena-human-preference-140k)

For two drafts the seven-question reader sets the forced choice. It beat the learned pair model on the predeclared average across the two tuning populations. A recommendation also needs the learned model to concur, a calibrated Reddit probability of at least 0.60, two reading orders favouring the same draft, comparable ease of following, and a confirmed incumbent choice. On 200 qualifying out-of-fold study prompts, 148 agreed with the vote. Full-field retrieval had no supported automatic-promotion threshold. The human rollout rule required at least 25 accepted decisive pairs, a lower 95% agreement bound of 65%, and a comparison with both incumbents on those same cases. [Selection record](development.json) · [Out-of-fold thresholds](frozen.json) · [Replication rule](REPLICATION.md)

## Jamie's choices

Jamie preferred **B on both new pairs**. The frozen Judge predicted both and qualified the briefcase story. On the dragon story the seven-question reader chose B and the learned model leaned toward A, so the Judge abstained. The plain reader selected B on the briefcase and A on the dragons in its primary order. Both pairs used fresh model-written drafts for public study prompts. The writers received just the writing request. The predictions were sealed before Jamie answered. [Predictions](personal/pre-ballot.json) · [Briefcase ballot](personal/human-briefcase.json) · [Dragon ballot](personal/human-dragons.json)

Jamie had previously liked both machine-language drafts and preferred A. The frozen Judge forced B and abstained. It also withheld recommendations when its forced choices favoured the rejected *All My Hands* version of *A New Body* and the rejected final of *What the Town Owed Her*. Jamie liked specific parts of the later heist and had asked for the original town story back. For *The Weight of Falling Up*, Jamie disliked one version and liked the later ending with a reservation about the levitation peer. The surviving records do not establish the exact earlier reviewed text. These historical observations keep their original scope. [Version-specific feedback](../top1-2026-11-27/personal/feedback.json) · [Frozen Judge's historical record](personal/historical-record.json)


## Testing alternatives for two-draft Writer decisions

| Method on the same 79 decisive development votes | Choices matching the voter | Correct among qualified choices |
|---|---:|---:|
| Active two-draft policy | 48 | 17/26 |
| Plain reader | 48 | 45/71 |
| Higher-effort requester-style reader | 49 | 21/32 |
| Higher-effort plain reader | 46 | 36/55 |
| Stanford Creative Writing Verifier | 45 | No qualified choices |
| Skywork reward model | 43 | No qualified choices |
| Both reward models | 47 | No qualified choices |
| Stanford and trained pair score | 46 | No qualified choices |
| Skywork and trained pair score | 42 | No qualified choices |
| Both reward models and trained pair score | 47 | No qualified choices |

The higher-effort readers each read the two stories in both orders. They supplied 400 auditable responses over the full 100-case development sample, including 21 human ties. The two scalar models scored each draft from their pinned checkpoints. Across the 96 Reddit calibration pairs and 100 human pairs, each supplied 392 scores with input hashes. The Stanford model used its published story-only format and was trained on WritingPrompts preferences, so any Reddit overlap would limit a comparison there. Skywork scored the prompt and draft together. The best reward-model candidate agreed with 47 of 79 votes. The original policy agreed with 48. Both challenger screens kept the existing pair policy. [Higher-effort trial](prompt-reader/arena/metrics.json) · [Raw higher-effort ballots](prompt-reader/arena/ballots) · [Reward trial and saved scores](reward-trial/development.json) · [Stanford verifier](https://huggingface.co/SAA-Lab/Llama8B-CreativeWritingVerifier) · [Skywork model](https://huggingface.co/Skywork/Skywork-Reward-V2-Qwen3-0.6B)

## Using the Judge to tune the Writer

Run a baseline and candidate on shared prompts, then compare the saved runs with `versus.py judge-runs` and `writer_tuning.py`. The report counts each prompt once and shows where each reader agreed across orders. It gives an exact interval for the difference in win shares. Identical drafts and disagreements are unresolved in the agreement measure. Missing drafts are listed. The follow, heart, humor, dialogue, stakes, payoff and prompt marks show where the change affected the reading.

The report describes the Judge's comparative preferences across prompts. The independent test of individual replacements required at least 25 qualified human decisions and a 95% lower bound of 65% for their accuracy. The original policy reached 49 decisions with a 55.5% lower bound. The active release provides advice for two-draft Writer comparisons. Writer selections preserve the incumbent drafts. [Writer commands](../../README.md#rank-drafts-for-the-writer) · [Independent human outcomes](arena-pooled/metrics.json)

## Training and verification

The supervised text models learned from 88,075 stories in 10,028 study threads and 156,957 within-prompt comparisons. They included lexical features, passage embeddings, and alternatives that adjusted the training comparisons for posting time. The reader features were fit on another 384 prompts. On 192 tuning threads the final field model retrieved 72 winners, the seven-question reader 63, and the plain reader 64. The field model combines text signals and two counterbalanced readings of complete prose. The test contains 1,967 stories across 240 threads from the next source shard. Prediction uses the prompt, blind stories and readings. [Protocol](PROTOCOL.md) · [Development candidates](development.json) · [Training counts](training.json) · [Source corpus](https://huggingface.co/datasets/euclaise/WritingPrompts_preferences)

The main tests and the second whole-field confirmation used the same Codex CLI model request, GPT-6.2 Astra at low effort. Its event stream records the requested model and session. The earlier Opus development run reached its weekly limit. Both Opus readers retrieved 45 winners on the 127 completed tuning brackets. On the separately archived previous 80-prompt test, Opus retrieved 26 winners in each arm and the new portable model retrieved 20. [Partial Opus record](opus-development.json) · [Previous 80](previous80.json)

The independent Reddit and first two human cohorts contain 7,326 field-reader story ratings and 9,476 incumbent pair ballots, including both orders. All counted responses passed the strict parser and no-tool check. Rejected attempts are stored separately. Source stories stay in the local reconstruction cache. The archive retains settings, assignments, raw readings, hashes, score components and prompt-level predictions. [Full-field raw readings](astra/confirm/field-ballots) · [Reader comparison ballots](astra/confirm/ballots) · [Evidence checksums](EVIDENCE.sha256)

From the repository root, the following commands check the archived data and replay the results. Add `--source` to a population replay to recheck the exact request hashes against reconstructed texts in `tmp/judge-ranker`. The offline replay uses the saved model scores and checks the raw ballot assignments in both orders.

```powershell
py -3.13 judge/rank_eval.py verify
foreach ($s in 'confirm','confirm/top-two','confirm/matched','arena','arena-replication','confirm-fusion') { py -3.13 judge/rank_eval.py $s }
py -3.13 judge/rank_replication.py combine
py -3.13 judge/field_confirmation.py decide
py -3.13 judge/prompt_reader.py replay arena
py -3.13 judge/reward_trial.py develop
py -3.13 judge/rank_replication.py activate
py -3.13 judge/rank_replication.py verify-personal
py -3.13 -m unittest discover -s judge -p 'test_*.py'
```

To rederive the fusion itself from a fresh clone, reconstruct its held-out prompts and ratings before applying the saved fusion weight. The source download is pinned by checksum.

```powershell
py -3.13 judge/field_confirmation.py prepare
py -3.13 judge/field_reader.py replay confirm-fusion --provider astra
py -3.13 judge/field_fusion.py confirm-fusion
```
