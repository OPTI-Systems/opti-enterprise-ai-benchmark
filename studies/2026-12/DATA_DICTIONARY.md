# Data dictionary

CSV files are UTF-8 with headers and decimal points. Empty cells mean unavailable or not applicable. They are not zero. Monetary units are estimated USD. Proportions are on a 0 to 1 scale unless a field denotes a count or a score out of 100. Model names map to the API identifiers in [experiment.json](../../config/experiment.json).

## Recorded data

| File in `data/` | Rows and fields |
|---|---|
| `runs.csv` | 60 planned runs. Original `id`; unique `model`, `task`, `rep`; final `status` (complete, incomplete, invalid_json); `model_returned`; `elapsed` and `api_seconds` in seconds; token counters (`input_tokens`, `output_tokens`, `cached_tokens`, `cache_write_tokens`, `reasoning_tokens`) as recorded by provider adapters; `cost_usd`; `cost_known` (1 complete, 0 incomplete); `fetch_count`, `pages_visited`, `finish_reason`, `score` (0 to 100). Token counters are not necessarily comparable or additive. |
| `metrics_long.csv` | 525 run/metric records. `run_id`, `model`, `task`, `rep`, `metric`, `value`. Failed runs have only score=0. |
| `reported_overall.csv` | Original per-model `overall`, `cost_usd`, `cost_complete` (yes/no). |
| `reference_summary.csv` | Counts by task and kind: candidate rows, distinct accepted and rejected canonical keys, mixed-verdict keys and manual rows. T2 accepted records are graded pairs, not all relevant. Node counts are not the node F1 denominator. |
| `search_grade_counts.csv` | Grade (0 to 3) and number of pairs across 2,000 query-product pairs. |
| `dimension_type_counts.csv` | `dim_code` and accepted association counts by type. Each canonical group is counted once. |
| `interventions.csv` | 11 recorded recovery events: `run_id`, date, event, claims dropped. Not a complete attempt log. |
| `guide_reference_candidates.jsonl` | 4,742 guide candidate variants. Public `candidate_id`; task and kind (claim, edge, node); `canonical_group` scoped to task/kind; verdict; review flags (`numeric_ok`, `evidence_ok`, `type_ok`, `manual_entry`); original guide-only payload. Candidate-to-run associations are absent. |
| `source_manifest.json`, `private_report_sha256.txt` | SHA-256 of privately retained source archives. These are provenance records, not public inputs. |

## Metrics

| Field | Definition |
|---|---|
| `score` | Recorded task composite (0 to 100), zero for unusable final results. |
| `tp`, `fp`, `fn` | Matched reference keys, rejected or unmatched predictions, and missed reference keys. |
| `precision`, `recall`, `f1` | Extraction or directed edge metrics. Guide recall is relative to the pooled reference. |
| `numeric_f1` | T1 numeric-validated association F1. |
| `exact_products` | T1 count of completely correct products out of 200 per repetition. |
| `ndcg`, `top1` | T2 nDCG@3 and normalized top-1 relevance including the no-match convention. |
| `recall_at3` | T2 recall at rank 3 over items of grade 2 or higher, including the no-eligible-item convention. |
| `hard_ok`, `incompatible` | T2 recorded flag metrics. All T2 runs have hard_ok=1; the independent violation field was not used. These values do not establish technical compliance. |
| `successes` | T2 query count meeting the historical success rule (nDCG ≥ 0.8, normalized top1=1 and hard_ok=1, or correct no-match). |
| `no_match_correct` | T2 correct empty-query count. |
| `classification`, `evidence` | Reference-key fractions with accepted classification or evidence. The T1 score converts evidence to the predicted-key denominator; T1 classification is not meaningful. |
| `coverage` | T3 fraction of six visited pages, in usable-output metrics. |
| `node_f1` | T4b structural node F1. Four canonical node groups include mixed verdicts. |

The formulas and aggregation rules are in [METHODOLOGY.md](METHODOLOGY.md).

## Derived data

| File in `results/` | Contents |
|---|---|
| `model_summary.csv` | Weighted score, usable/planned runs, cost and completeness, cumulative recorded elapsed minutes and final failure cost. |
| `task_summary.csv` | Model/task results: planned and usable runs, mean score over all runs and over usable results, min/max, sample SD, cost and completeness, median elapsed seconds. |
| `metrics_valid_only.csv` | Model/task/metric count, mean, min/max and sample SD over usable observations only. |
| `cost_metrics.csv` | Unit label, summed correct units, recorded cost and completeness, scaled cost per delivered unit. Blank if undefined or incomplete. |
| `failed_runs.csv` | Six unusable final results with run ID, model/task/rep, status, finish reason and cost. |
| `sensitivity.csv` | Original weighted score, equal-task-weight score, score without the T2 hard_ok term and alternative T2 mean. All on a 0 to 100 scale. |
| `run_variability.csv` | Per model/task: n_planned, n_usable, rep1 to rep3, mean, minimum, maximum, range and sample SD, including failures at zero. |

## Guide references

The three CSVs in [datasets/guide-1/references/](../../datasets/guide-1/references/) have one row per accepted canonical group. `accepted_variant_count` counts variants; `accepted_candidate_ids_json` and `accepted_variants_json` are JSON arrays of IDs and complete accepted records. The group is scoped to its task and kind. The underlying payload's `operator` field is the mathematical comparison (eq, gt, range, etc.), not an author identifier.

The tables contain 227 web claims, 187 document claims and 144 directed references. Rejected variants and node judgments remain in the JSONL. The derived CSVs keep full numerical precision; the study rounds displayed values.
