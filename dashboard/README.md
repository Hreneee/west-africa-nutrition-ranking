# Multi-Criteria Decision Analysis for Nutrition Prioritization in West Africa

One-page React + TypeScript + Vite dashboard prototype for presenting the nutrition-ranking pipeline as an accessible decision-support work sample.

## Run Locally

```bash
cd dashboard
npm install
npm run dev
```

## Build

```bash
cd dashboard
npm run build
npm run preview
```

## Deploy to GitHub Pages

This app uses `base: "./"` in `vite.config.ts`, so the built files can be served from a GitHub Pages project path.

Option 1, deploy with the included `gh-pages` script:

```bash
cd dashboard
npm install
npm run deploy
```

Option 2, use GitHub Pages or GitHub Actions to publish the `dashboard/dist` directory after running:

```bash
cd dashboard
npm run build
```

### Pipeline snapshot

After running the default pipeline and revision diagnostics, run `python3 scripts/export_dashboard.py` from the repository root. Commit `dashboard/src/data/results.json` with the pipeline outputs. Vercel builds the dashboard from this snapshot without Python or a live data service.

The score histogram covers all 834 foods. The searchable preview shows the top 25 under literature weights and their ranks under three alternative schemes. The heatmap uses the first eight entries. The nutrient filter uses each food’s three largest benchmark percentages. Short names and categories are stored in `foodLabels.json`. Both reviewed yeast entries are excluded, leaving 28 exclusions and zero pending reviews.

## Visual Asset Attribution

The hero map uses `src/assets/west-africa-map.svg`, adapted from Wikimedia Commons:

- File: `Africa-countries-western.svg`
- Author: ReneeWrites
- License: Creative Commons Attribution 4.0 International
- Source: https://commons.wikimedia.org/wiki/File:Africa-countries-western.svg
