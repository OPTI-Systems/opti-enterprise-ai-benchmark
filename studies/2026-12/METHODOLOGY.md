# Methodology

Experiment: 4 to 7 December 2026. Edition 1.1.

The authors reconciled the initial design with the final settings, clarification workbook and report exports. The [study](STUDY.md) contains the results. This protocol was not preregistered.

## Execution

Each task ran three times per model. The [API settings](../../config/experiment.json) specify 65,536 output tokens, a 1,800-second timeout and a ten-fetch limit. The identifiers match all 60 run records. Exact immutable revisions were not recorded. Provider compute, effective output capacity and budget controls were not standardized.

| Task | Input and execution |
|---|---|
| T1 | Two matched lots of the same 200 products. Product ID, SKU and description, dimension rules, relevant PHP code and database schemas. Extract dimensions from the description using all defined rules. |
| T2 | Ten queries against the closed catalogue, at most three ranked products per query. No T1 results were supplied. |
| T3 | Common fetch interface over a six-page snapshot captured on 4 December 2026. Every run recorded six visited pages and six fetches. Other guide pages and external sources were excluded. |
| T4a | Common extracted text of the 172-page PDF, including physical page markers. Images were excluded but available diagram text was retained. |
| T4b | Same extracted text as T4a. Explicit links to sections, annexes and other guides. Other guide contents were not supplied. |

The [task prompts](../../prompts/) are archived unchanged. T4a mentions native PDF, but the actual input was extracted text. No web access was requested for the document tasks.

## Human review

T1 review covered all 200 descriptions and yielded 506 accepted product-dimension associations, including four manual additions. T2 graded all 2,000 query-product pairs from 0 to 3, including compatibility. All 12 T2 runs recorded `hard_ok = 1` because the independent violation field was unused.

The guide reviewer checked candidate claims and links against the source and grouped equivalents. The reference contains 227 web claims, 187 document claims and 144 directed references. Four T4b node groups include mixed verdicts, so edge F1 is the main result.

The [pooled reference](../../datasets/guide-1/references/README.md) retains accepted variants and may omit information missed by all models. Blinding and inter-rater agreement were not documented. Rejected claims may include out-of-scope inferences.

## Output validation

On 4 December we corrected the date-only unit check. On 7 December the validator began removing Markdown fences and dropping schema-invalid guide claims (Option B). The logs record eight revalidations, including five under Option B, and nine claims dropped across four runs. Two technical retries and a resumed Sonnet lot were recorded.

All 60 run positions were retained. Five outputs reached token limits and one contained invalid JSON. Final completion includes recovered results. There was no uniform replay. See the [intervention table](../../data/interventions.csv), which does not record every attempt.

## Metrics and scoring

TP is the recorded count of matched reference keys, FP rejected or unmatched predictions and FN missed reference keys. Precision = TP/(TP+FP), recall = TP/(TP+FN), F1 = 2TP/(2TP+FP+FN). For the guide, recall refers to the pooled reference. Reported mean F1 is the mean of per-run F1 values.

T1 association keys combine product, dimensional type and normalized value. Numeric F1 additionally incorporates numeric validation. Completely correct products require all associations and numeric fields to match, with no extras.

T2 uses nDCG@3 with gain `2^grade - 1` and discount `log2(rank+1)`. Top-1 relevance is normalized by the best available grade. An empty list receives full credit when no valid match exists. See the [success count definition](DATA_DICTIONARY.md#metrics).

The recorded composite formulas use components on a 0 to 1 scale. Multiply by 100 for the task score.

| Task | Formula |
|---|---|
| T1 | 0.70 F1 + 0.20 numeric F1 + 0.05 supported-prediction fraction + 0.05 for valid output |
| T2 | 0.80 nDCG + 0.10 top-1 relevance + 0.10 hard_ok |
| T3 | 0.75 F1 + 0.10 classification + 0.10 evidence + 0.05 coverage |
| T4a | 0.80 F1 + 0.10 classification + 0.10 evidence |
| T4b | 0.80 edge F1 + 0.05 node F1 + 0.05 classification + 0.10 evidence |

T1's exported evidence metric uses the reference-key denominator. The composite uses the predicted-key denominator, calculated as evidence × (TP+FN)/(TP+FP). For guide tasks the classification and evidence components use the reference denominator.

All T2 runs receive ten points from the unused hard_ok term in the historical formula. We retain that formula and report an alternative below. An unusable final result receives zero and no semantic metrics. The overall score is 0.25 T1 + 0.25 T2 + 0.125 T3 + 0.125 T4a + 0.25 T4b, using each task's mean over all three repetitions.

## Alternative calculations

The first alternative gives each task mean 20% weight. The second retains the original weights but replaces T2 with `100 × (0.8 × nDCG + 0.1 × top1)/0.9`. Failed runs remain at zero. [Both alternatives](../../results/sensitivity.csv) preserve the original ordering and do not replace the historical scores.

The [variability table](../../results/run_variability.csv) reports all three scores, their mean, range and sample standard deviation for each model/task combination. We do not claim statistical superiority.

## Cost and recorded time

Costs use the configured historical rates, including cache rates and the Astra long-context adjustment. Estimates exclude staff time and promotional credits. One Astra T3 charge is incomplete; its total is a lower bound.

Cost per 100 delivered units is 100 times the recorded cost across all three repetitions divided by the summed number of correct units in usable results. The T2 export uses cost per query meeting the recorded success rule instead. Failed runs contribute cost but no units. A unit cost is omitted when accounting is incomplete or there are no delivered units.

Recorded elapsed time includes local processing and rate-limit waits. Abandoned attempts may be missing.

## Reproduction and disclosures

The [calculation script](../../scripts/reproduce.py) reproduces the results and guide reference grouping, not the original API execution or independent item-level scoring. [source_manifest.json](../../data/source_manifest.json) identifies the privately retained evidence.

OPTI's Google Cloud partnership and the use of GPT-6.2 Astra via ChatGPT to prepare the study and repository are disclosed in [Section 8](STUDY.md#8-data-availability-and-disclosures).
