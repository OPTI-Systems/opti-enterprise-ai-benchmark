# Limitations

## Scope

The study covers one industrial catalogue, ten queries and one Romanian-language guide, with three repetitions per model and task. Results are descriptive. The guide was published in January 2026, so prior exposure during model training cannot be ruled out. Randomized run order was not documented. The existing search engine was not a baseline. The experiment does not evaluate autonomous coding, unrestricted web research or image interpretation.

## Reference data

The guide reference pools human-reviewed outputs and may omit information missed by every model. Blinding and inter-rater agreement were not documented. The web and PDF-text references were not aligned claim by claim, so their differences cannot be attributed to input format. The three canonical reference tables group existing accepted variants rather than adding new annotations.

## Execution and scoring

Provider compute was not matched. Output capacity, caching and budget controls differed. The validator changed during testing, and recovery was not uniform. Final completion is not first-pass completion.

All T2 runs recorded hard_ok = 1 because the separate hard-violation field was unused. Compatibility entered the relevance grades instead. The original score retains that term. Four T4b node groups include mixed verdicts, so edge metrics are the main result. The two alternative scoring calculations are retrospective. Observed ranges are not confidence intervals.

One Astra web-run charge is incomplete. Recorded API costs are usage estimates that exclude staff time. Recorded elapsed durations include local overhead and may omit abandoned attempts.

## Reproduction

The full prompt assembly, final runner, raw responses and candidate-to-run associations are not included. Proprietary industrial inputs and item-level judgments are withheld. The public files reproduce the published calculations and grouping of guide variants; they cannot reproduce the original API execution or independent item-level scoring.

This is an internal study by OPTI Software, a Google Cloud Partner. The study also discloses extensive assistance by GPT-6.2 Astra through ChatGPT in preparing the publication and repository. See [the full disclosures](STUDY.md#8-data-availability-and-disclosures).
