# Multi-Criteria Decision Analysis for Nutrition Prioritization in West Africa

## Production

[The existing Vercel site](https://west-africa-nutrition-ranking-dashb.vercel.app/) embeds [Nutrition-Library](https://public.tableau.com/views/Nutrition-Library/Overview) via Tableau Embedding API v3. Publish updates over the same Tableau workbook to refresh all four views. Preserve the sheet names and check access signed out. The page selector switches Tableau sheets and offers a direct link if the embed fails. On small screens the fixed workbook scrolls horizontally.

To change the workbook, set VITE_TABLEAU_VIEW to its public Overview URL without query parameters and rebuild. Set it to legacy to restore the React dashboard. Test in preview before merging dashboard changes into main. Keep the existing Vercel project and domain.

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

The score histogram covers all 834 foods. The ranking model selector sorts all 834 foods by the selected scenario. The chart and table show the first 8 and 25 matches respectively, with global ranks and scenario-specific scores. Search and filters apply before the display limit. The heatmap and histogram retain the literature-weighted baseline. The nutrient filter uses each food’s three largest benchmark percentages. Short names and categories are stored in `foodLabels.json`. Both reviewed yeast entries are excluded, leaving 28 exclusions and zero pending reviews.

## Visual Asset Attribution

The hero map uses `src/assets/west-africa-map.svg`, adapted from Wikimedia Commons:

- File: `Africa-countries-western.svg`
- Author: ReneeWrites
- License: Creative Commons Attribution 4.0 International
- Source: https://commons.wikimedia.org/wiki/File:Africa-countries-western.svg
