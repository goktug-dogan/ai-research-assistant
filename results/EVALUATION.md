# Test and evaluation record

## Verified software testing

The test log, `unit_test_results.txt`, records 22 passing software tests with FastAPI TestClient, PDF extraction and deterministic model test doubles. These are not a test of language-model answer quality.

## Live benchmark — 28 December 2026

Eight predefined scenarios (Q01–Q08) were executed with Qwen3 8B in the user's local Ollama setup. The team supplied the run artifact. It contains 16 final responses and 24 model calls with the same retrieved passages for the baseline and optimized workflow. There were no reported API errors. The benchmark files were checked against each other and the scenario definitions.

### Scoring rubric (AI-assisted document review)

For each scenario: 0 = inadequate, 1 = partially correct/supported/complete, 2 = satisfactory.

- **Correctness**: the answer's assertions are factually correct and properly attributed.
- **Groundedness**: assertions are supported by the supplied passages or correctly acknowledge unavailable information; a separate citation count is not used to penalize uncited but supported baseline text.
- **Completeness**: required values and reasoning appear in the answer or declared limitations; facts hidden only inside attached quotations do not count as completed answer content.

The reviewed CSV contains the individual scores and justifications. These were assigned via AI-assisted examination of each actual output and the two synthetic source documents. They are **not independently human-graded results**; team review is recommended. Correctness and groundedness are related dimensions, not independent measurements.

| Metric | Zero-shot Baseline | Optimized |
| --- | ---: | ---: |
| Correctness | 13/16 | 15/16 |
| Groundedness | 12/16 | 15/16 |
| Completeness | 14/16 | 14/16 |
| Total (max 48) | 39 (81.25%) | 44 (91.67%) |
| Mean keyword recall across 6 eligible cases | 80.55% | 77.78% |
| Valid exact quotations | 0 (not required) | 19 |
| Rejected quotations | 0 | 0 |
| Mean latency | 4,182.625 ms | 6,979.375 ms |
| Median latency | 1,119.5 ms | 4,911 ms |
| Mean total tokens (input + output) | 334.375 | 1,514.375 |
| Model calls | 8 | 16 |
| API errors | 0 | 0 |

The 19 optimized quotations were independently matched as contiguous normalized text spans to their source chunk IDs, filenames and page numbers. Exact lexical presence is not proof of logical entailment. Baseline does not require structured evidence, so zero citations is not itself a factual error. Zero rejected quotations refers to final returned evidence and does not establish a zero hallucination rate.

The optimized workflow increased the rubric total by five points (10.42 percentage points), but completeness remained unchanged and keyword recall fell. Q02 omitted the worksheet group's score in both workflows; Q05 omitted one score in baseline and two scores in the optimized answer (the quoted evidence did contain those two scores). Q06 improved causal phrasing from “led to” to “associated with.” Both workflows abstained from inventing a p-value or an author name. Only one optimized answer had an inline source identifier, even though evidence was provided in a separate array. Future prompt refinement should require per-group numerical coverage and inline source IDs. These additional refinements have not been executed or measured.

The first baseline request lasted 24.161 seconds; this is an outlier and might include model load overhead, but loading data was not recorded. Excluding Q01 from both variants gives mean latency 1.329 seconds for baseline and 7.176 seconds for optimized. No claim of statistical significance is made. The run covers only eight questions and two synthetic documents.

## Reproducibility

Original uploaded run: `raw/live_20261228_122902.csv` and `raw/live_20261228_122902.json` (preserved unchanged; JSON is encoded CP1254). The UTF-8 normalized JSON and scored CSV are stored one directory above. `benchmark_summary.json` contains checksums of the originals and the derived aggregate metrics. Future benchmark exports use explicit UTF-8 encoding.

To repeat the experiment with Ollama and the configured Qwen3 8B model:

```bash
python -m tests.benchmark
```
