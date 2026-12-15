# Multi-Criteria Decision Analysis for Nutrition Prioritization in West Africa

This project targets a resource-constrained population health problem by ranking foods in West Africa. The goal is not to produce a generic nutrient-density score. The pipeline combines food composition data, PubMed-derived deficiency signals, and TOPSIS multi-criteria decision analysis so rankings reflect region-relevant nutrition priorities.

The PubMed component is a structured literature scan, not a systematic review. The output should be interpreted as a transparent prioritization tool, not a definitive policy recommendation.

## Current Pipeline Status

The current pipeline uses dashed, threshold-agnostic filenames. 

Latest verified default run:

- Total WAFCT foods screened: `1028`
- Excluded by eligibility filter: `28`
- Pending manual review: `0`
- Eligible before complete-case filtering: `1000`
- Missingness threshold: `10%`
- Foods removed for missing retained nutrient data: `166`
- Foods ranked: `834`
- Nutrients used in TOPSIS: `17`

The latest run summary is saved at:

```text
outputs/pipeline-run-summary.txt
```

## Corrected Results (December 12, 2026)

The full pipeline was rerun at the default 10% missingness threshold with the same raw workbook and cached 675-record PubMed corpus. Available carbohydrate is now copied from WAFCT without subtracting fiber a second time, consistent with the source definition in the [WAFCT user guide, p. 12](https://www.fao.org/4/ca7779b/CA7779B.PDF). The `net_carbs` name remains only as a compatibility identifier. The correction removes all 66 negative carbohydrate values previously present among ranked foods; the corrected minimum is 0 g/100 g.

The food set (834 entries), scored criteria (17), and literature weights are unchanged. There are 243 nutrient–record matches; iron accounts for 123 (50.6173% of total weight), protein for 32 (13.1687%), vitamin A for 23 (9.4650%), and zinc and folate for 15 each (6.1728%).

### Effect on the previous ranking

Relative to commit `c58aaccfb2acd9ce448aa9dc61213ee3a1166eef`:

- All 834 scores change by more than 10⁻¹²; maximum absolute score change is 0.000230082 and mean absolute change is 0.000048613.
- 268 foods change rank; the largest absolute movement is 7 places.
- Spearman rank correlation is 0.999990174.
- The top ten foods and their order are unchanged.
- Corrected mean score is 0.088850719 and median is 0.070801299; the 10th and 90th percentiles are 0.061910318 and 0.129586129.

### Corrected top ten

| Rank | WAFCT code | Food | TOPSIS score |
|---:|---|---|---:|
| 1 | 04_007 | Carrot, boiled* (without salt), drained | 0.790404908 |
| 2 | 04_043 | Onion, fresh, boiled* (without salt), drained | 0.780839762 |
| 3 | 04_075 | Jute mallow (bush-okra), leaves, dried | 0.613190515 |
| 4 | 06_039 | Benniseed, dried, raw | 0.601538238 |
| 5 | 04_031 | Cowpea, leaves, dried | 0.513468556 |
| 6 | 01_001 | Fonio, white, whole grains, raw | 0.429226882 |
| 7 | 09_057 | Shrimp (crayfish), whole, dried | 0.384370943 |
| 8 | 04_069 | Turnip, boiled* (without salt), drained | 0.308136078 |
| 9 | 07_018 | Beef liver, boiled* (without salt), drained | 0.281401652 |
| 10 | 04_055 | Pumpkin, leaves, dried | 0.270411606 |

Asterisks in food names are retained from the source's calculated-food notation. Scores describe relative nutritional profiles under the configured weights. The high iron values for boiled carrot (65.2 mg/100 g) and boiled onion (62.9 mg/100 g) remain unchanged; they also appear in the published WAFCT and still need source-level verification.

### Supplementary weighting checks on the corrected pipeline

These revision analyses use the same 834 foods and recompute normalization, ideals, and scores in each scenario. Correlations compare average ranks; top-ten overlap counts shared foods.

| Scenario | Spearman correlation | Top-ten overlap | Carrot rank | Onion rank |
|---|---:|---:|---:|---:|
| Equal weights | 0.689822 | 2/10 | 31 | 33 |
| Half iron weight | 0.960196 | 8/10 | 1 | 2 |
| No iron weight | 0.728729 | 1/10 | 550 | 684 |

Equal weighting places lamb liver, stewed as part of a recipe, first; removing iron's weight places boiled beef liver first. These tests show the influence of weighting choices. Independent TOPSIS calculation matches the corrected pipeline to a maximum absolute difference below 10⁻¹². A completeness check finds 868 eligible foods complete on the final 17 criteria, versus 834 after the implemented 25-variable filter; that filtering policy has not been changed in this correction.

### Reproducing the correction and checks

```bash
python -m unittest discover -s tests
python scripts/run-pipeline.py
python scripts/compare_carbohydrate_correction.py
python scripts/revision_diagnostics.py --repo . --out outputs/revision-diagnostics
```

The comparison script reads the archived commit from local Git history. Outputs are `outputs/carbohydrate-correction-summary.json`, `outputs/carbohydrate-correction-comparison.csv`, and `outputs/revision-diagnostics/`. Raw food data and the PubMed cache are unchanged. The supplementary diagnostics were added during manuscript revision and are separate from the original pipeline design.

## Directory Layout

```text
west-africa-nutrition-ranking/
  data/
    raw/
      wafct_raw.xlsx
    processed/
      dashed pipeline outputs
  outputs/
    figures/
    pipeline-run-summary.txt
    removed-columns-log.csv
  scripts/
    config.py
    pipeline.py
    run-pipeline.py
    01_clean_wafct.py
    ...
    10_generate_figures.py
```

## Requirements

Use the project virtual environment if it already exists:

```bash
.venv/bin/python scripts/run-pipeline.py
```

If you need to recreate the environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

The pipeline uses the cached PubMed file:

```text
data/processed/pubmed-west-africa-deficiency-2015-present.csv
```

Do not refetch PubMed unless you intentionally want to update the literature record set.

If PubMed must be refetched, set an NCBI contact email in the environment before running the fetch script:

```bash
export NCBI_EMAIL="your-email@example.com"
.venv/bin/python scripts/03_fetch_pubmed.py
```

An optional `NCBI_API_KEY` environment variable may also be set for authenticated NCBI requests. Do not commit API keys or personal credentials.

## Data and Reproducibility Notes

This repository includes the small raw WAFCT workbook and cached PubMed abstract file used by the current run so the pipeline can be reproduced without changing the literature record set.

Data sources:

- WAFCT raw data: FAO/INFOODS West African Food Composition Table.
- PubMed abstract cache: structured scan results saved at `data/processed/pubmed-west-africa-deficiency-2015-present.csv`.
- Eligibility rationale sources are documented in Step 2 below.

The cached PubMed file should be treated as an input snapshot. Refetching PubMed can change support counts and TOPSIS weights because the indexed literature set can change over time.

## Recommended Run Command

Run the full default pipeline at the 10% missingness threshold:

```bash
.venv/bin/python scripts/run-pipeline.py
```

Run a different threshold, such as 5%, 10%, or 15%:

```bash
.venv/bin/python scripts/run-pipeline.py --threshold 5
.venv/bin/python scripts/run-pipeline.py --threshold 10
.venv/bin/python scripts/run-pipeline.py --threshold 15
```

Decimal thresholds also work:

```bash
.venv/bin/python scripts/run-pipeline.py --threshold 0.15
```

After running a non-default threshold for testing, rerun the default command if you want the outputs on disk to reflect the default 10% state.

## Interactive Dashboard Prototype

A polished one-page React + TypeScript + Vite dashboard prototype is available in:

```text
dashboard/
```

It demonstrates how the research pipeline could be translated into a public-facing decision-support interface. The prototype includes KPI cards, search and filter controls, score and literature-signal charts, a searchable results table, and interpretation notes.

### Pipeline snapshot

After running the default pipeline and revision diagnostics, run `python3 scripts/export_dashboard.py` from the repository root. Commit `dashboard/src/data/results.json` with the pipeline outputs. Vercel builds the dashboard from this snapshot without Python or a live data service.

The score histogram covers all 834 foods. The ranking model selector sorts all 834 foods by the selected scenario. The chart and table show the first 8 and 25 matches respectively, with global ranks and scenario-specific scores. Search and filters apply before the display limit. The heatmap and histogram retain the literature-weighted baseline. The nutrient filter uses each food’s three largest benchmark percentages. Short names and categories are stored in `foodLabels.json`. Both reviewed yeast entries are excluded, leaving 28 exclusions and zero pending reviews.

Run locally:

```bash
cd dashboard
npm install
npm run dev
```

Build for deployment:

```bash
cd dashboard
npm run build
npm run preview
```

Deploy to GitHub Pages with the included `gh-pages` script:

```bash
cd dashboard
npm run deploy
```

The dashboard uses `base: "./"` in `dashboard/vite.config.ts`, which keeps the build portable for GitHub Pages project hosting.

## Pipeline Order

The full pipeline is implemented in:

```text
scripts/pipeline.py
```

The safest way to run everything is `scripts/run-pipeline.py`. The numbered scripts are also available for step-by-step execution.

### Step 1: Base Cleaning

Command:

```bash
.venv/bin/python scripts/01_clean_wafct.py
```

Input:

```text
data/raw/wafct_raw.xlsx
```

Operations:

- Keep valid WAFCT food rows.
- Preserve food identifiers: `Code`, `Food name in English`, and `Scientific name`.
- Remove non-nutrients fields such as water, ash, alcohol, energy, metadata, conversion factors, redundant totals, and duplicate nutrient forms.
- Copy WAFCT available carbohydrate directly into the legacy `net_carbs` column. WAFCT already excludes fiber when calculating this variable, so no further fiber subtraction is performed.
- Retain fiber as a separate benefit criterion and available carbohydrate as a cost criterion. The legacy column and nutrient key are retained for compatibility with existing exports and term dictionaries.

Outputs:

```text
data/processed/wafct-clean-base.csv
outputs/removed-columns-log.csv
```

### Step 2: Food Eligibility Screening

Command:

```bash
.venv/bin/python scripts/02_screen_food_eligibility.py
```

Operations:

- Apply frozen local eligibility rules before missingness filtering and TOPSIS.
- Exclude non-recommendable food composition entries such as culinary additives, caustic compounds, minor-use condiments, spices, sweeteners, and seasoning ingredients.
- Exclude `manual_review` foods from TOPSIS until reviewed.
- Write a direct alert file when manual review is needed.
- Create an empty override file if one does not already exist.

Outputs:

```text
data/processed/food-eligibility-rules.csv
data/processed/food-eligibility-screened.csv
data/processed/food-eligibility-excluded-log.csv
data/processed/food-eligibility-overrides.csv
outputs/manual-review-required-foods.csv
```

Manual review behavior:

- The pipeline prints `MANUAL REVIEW REQUIRED` when review-pending foods exist.
- Review-pending foods are excluded from TOPSIS by default.
- Do not edit `food-eligibility-screened.csv`; it is regenerated each run.
- To approve or exclude a reviewed exception, add only that food to `food-eligibility-overrides.csv`.

Default statuses:

- `eligible`: included in later pipeline steps.
- `exclude`: excluded before missingness filtering and TOPSIS.
- `manual_review`: excluded before TOPSIS until resolved by override.

### Eligibility decisions (December 14, 2026)

| Code | Food | Decision |
|---|---|---|
| `13_017` | Yeast, dried | Exclude as an ingredient |
| `13_018` | Yeast extract, Marmite | Exclude as a condiment |

Both decisions are recorded in `data/processed/food-eligibility-overrides.csv`. The full rerun at the 10% threshold confirmed 28 exclusions and no pending reviews. Both entries were already withheld while pending, so all 834 scores and ranks and all 17 nutrient weights are unchanged.

After editing the override file, rerun:

```bash
.venv/bin/python scripts/run-pipeline.py
```

The eligibility filter exists because WAFCT is a food composition reference, not a list of standalone food recommendations. WAFCT includes foods, ingredients, recipes, condiments, additives, and recipe-calculation items. That is useful for nutrient composition work, but a TOPSIS ranking for food prioritization should not rank caustic compounds, processing aids, or tiny-use condiments as recommended foods.

Source basis:

- FAO/INFOODS describes WAFCT 2019 as an expanded food composition table with foods and recipes for Western Africa and provides both a user guide and datasheets: [FAO/INFOODS databases](https://www.fao.org/infoods/infoods/tables-and-databases/faoinfoods-databases/en/).
- AGRIS/FAO describes food composition data as supporting nutrition-sensitive agriculture, processing, labelling, food-based dietary guidelines, nutrition education, communication, and legislation: [AGRIS WAFCT record](https://agris.fao.org/search/en/records/64746e10d2d44cfaede23fa3).
- MedlinePlus identifies potassium carbonate and potassium hydroxide as caustic poisoning hazards, which supports excluding `Potash, solid` from direct food recommendations: [potassium carbonate](https://medlineplus.gov/ency/article/002481.htm), [potassium hydroxide](https://medlineplus.gov/ency/article/002482.htm).

The current default rules exclude clear non-recommendable entries such as:

- `Potash, solid`
- `Baking soda (sodium bicarbonate)`
- `Salt`
- seasoning cubes
- vinegar
- code group `13` condiments, spices, additives, sweeteners, and minor-use ingredients
- Ovaltine beverage/powder products

### Step 3: Missing Data Filtering

Command:

```bash
.venv/bin/python scripts/02_select_nutrients.py --threshold 10
```

Operations:

- Calculate missingness for model nutrient columns.
- Use only foods that passed eligibility screening.
- Retain nutrients with missingness less than or equal to the threshold.
- Remove any food that still has missing data for any retained nutrient.
- Write the nutrient dictionary with search terms.
- Write nutrient directionality.
- Write the deficiency dictionary.

Outputs:

```text
data/processed/wafct-nutrients-filtered.csv
data/processed/complete-case-food-removal-log.csv
data/processed/missingness-summary.csv
data/processed/nutrient-dictionary.csv
data/processed/nutrient-directions.csv
data/processed/deficiency-dictionary.csv
```

### Step 4: Text Mining Support Counts

Command:

```bash
.venv/bin/python scripts/05_text_mining.py
```

Operations:

- Load cached PubMed title and abstract records.
- Detect nutrient terms using case-insensitive regex matching with word boundaries.
- Count a nutrient at most once per abstract.
- Count support only when a nutrient term co-occurs with deficiency context.
- Use targeted deficiency terms where available, such as anemia for iron and night blindness for vitamin A.
- Avoid blanket generation of noisy `<nutrient> deficiency` terms for every nutrient.

Outputs:

```text
data/processed/abstract-nutrient-flags.csv
data/processed/nutrient-abstract-support-counts.csv
```

### Step 5: Nutrient Weight Construction

Command:

```bash
.venv/bin/python scripts/06_build_nutrient_weights.py
```

Operations:

- Remove nutrients with zero supporting abstracts.
- Normalize positive support counts so weights sum to 1.

Output:

```text
data/processed/nutrient-weights.csv
```

### Step 6: Raw Decision Matrix

Command:

```bash
.venv/bin/python scripts/07_build_decision_matrix.py
```

Operations:

- Keep foods and nutrients present in all required inputs:
  WAFCT filtered data, positive-support weights, and directionality.
- Convert nutrient values to numeric.
- Stop with an error if any missing nutrient value remains.
- Use only foods retained by eligibility screening and complete-case filtering.
- Save the raw matrix before normalization.

Output:

```text
data/processed/decision-matrix-raw.csv
```

### Step 7: Normalized Decision Matrix

Performed by the same command as Step 6:

```bash
.venv/bin/python scripts/07_build_decision_matrix.py
```

Operation:

- Apply vector normalization to each nutrient column.

Output:

```text
data/processed/decision-matrix-normalized.csv
```

### Step 8: Weighted Decision Matrix

Performed by the same command as Step 6:

```bash
.venv/bin/python scripts/07_build_decision_matrix.py
```

Operation:

- Multiply each normalized nutrient column by its literature-derived weight.

Output:

```text
data/processed/decision-matrix-weighted.csv
```

### Step 9: TOPSIS Results

Command:

```bash
.venv/bin/python scripts/08_run_topsis.py
```

Operations:

- Determine ideal best and ideal worst values for each nutrient.
- Use nutrient directionality:
  `benefit` means higher is better; `cost` means lower is better.
- Calculate Euclidean distance to ideal best and ideal worst.
- Calculate the TOPSIS closeness coefficient.
- Rank foods in descending score order using `method="min"`.

Outputs:

```text
data/processed/topsis-ideal-worst-solutions.csv
data/processed/topsis-results.csv
```

TOPSIS is fully inspectable through three matrix files plus the final result:

```text
decision-matrix-raw.csv
decision-matrix-normalized.csv
decision-matrix-weighted.csv
topsis-results.csv
```

Use these files to verify the transformation from nutrient values to normalized values, weighted values, distances, scores, and ranks.

The raw decision matrix is complete-case only. Missing nutrient values are not imputed. If missing values survive the complete-case filtering step, the pipeline raises an error instead of silently filling them.

### Step 10: Post-Hoc RDI Coverage

Command:

```bash
.venv/bin/python scripts/09_rdi_check.py
```

RDI coverage is post-hoc interpretation only. It is not part of TOPSIS scoring.

The RDI files use the refined eligible and complete-case TOPSIS results. Foods removed by eligibility screening or missing retained nutrient data are not included.

Outputs:

```text
data/processed/rdi-coverage-top-foods-long.csv
data/processed/rdi-coverage-top-foods-wide.csv
```

### Step 11: Figures

Command:

```bash
.venv/bin/python scripts/10_generate_figures.py
```

Current figures:

```text
outputs/figures/figure-1-abstract-support-counts.png
outputs/figures/topsis-score-distribution.png
outputs/figures/top-20-foods-topsis-score.png
outputs/figures/rdi-coverage-heatmap-top-10-foods.png
```

Figure rules:

- Figures use dashed filenames.
- Figures use the standard project palette:
  blue for literature support, green for distributions, orange for top-ranked foods, and blue-green heatmap scaling for RDI coverage.
- Figure 1 explains abstract support counts.
- Bar plots print exact support counts or TOPSIS scores directly on the figure.
- The TOPSIS distribution figure shows score spread rather than only reporting a mean.

## Processed Outputs

The active processed outputs are:

```text
data/processed/wafct-clean-base.csv
data/processed/food-eligibility-rules.csv
data/processed/food-eligibility-screened.csv
data/processed/food-eligibility-excluded-log.csv
data/processed/food-eligibility-overrides.csv
data/processed/wafct-nutrients-filtered.csv
data/processed/complete-case-food-removal-log.csv
data/processed/missingness-summary.csv
data/processed/nutrient-dictionary.csv
data/processed/nutrient-directions.csv
data/processed/deficiency-dictionary.csv
data/processed/abstract-nutrient-flags.csv
data/processed/nutrient-abstract-support-counts.csv
data/processed/nutrient-weights.csv
data/processed/decision-matrix-raw.csv
data/processed/decision-matrix-normalized.csv
data/processed/decision-matrix-weighted.csv
data/processed/topsis-ideal-worst-solutions.csv
data/processed/topsis-results.csv
data/processed/rdi-coverage-top-foods-long.csv
data/processed/rdi-coverage-top-foods-wide.csv
outputs/manual-review-required-foods.csv
```

## Troubleshooting

If the run fails:

1. Confirm the raw workbook exists:

   ```text
   data/raw/wafct_raw.xlsx
   ```

2. Confirm the cached PubMed file exists:

   ```text
   data/processed/pubmed-west-africa-deficiency-2015-present.csv
   ```

3. Run the full pipeline instead of individual scripts:

   ```bash
   .venv/bin/python scripts/run-pipeline.py
   ```

4. If you run individual scripts, run them in the numbered order.

5. Check the latest run summary:

   ```text
   outputs/pipeline-run-summary.txt
   ```
