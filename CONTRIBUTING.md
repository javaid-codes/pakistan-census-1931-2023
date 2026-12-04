# Contributing

Contributions are welcome through forks and pull requests. Keep each PR focused on one correction or a clearly related set of changes.

## Correct a number or transcription

Include the census year, area, table, printed page and PDF page, source URL, and the old and proposed values. For an Excel correction, give the filename, worksheet and cell or row. A small CSV with the corrections is useful because reviewers cannot easily compare binary Excel files.

Retain the original numerator, denominator, sex category and age basis. Do not replace a missing figure with zero, infer an unreported rate, average district percentages, or assign a value from a different year. Aggregate matching population and literate counts first, then divide. Check both the new district and remaining parent when a district splits.

The original 1931 workbooks contain many tables beyond literacy. A change to those workbooks does not automatically update the map. Include a corresponding literacy-data correction when applicable.

## Files used by the literacy map

All paths below are relative to `outputs/literacy_1931_2023/`.

| File | Role |
| --- | --- |
| `historical_literacy_records.json` | Historical observations and their provenance |
| `historical_source_counts.csv`, `feudal_tanawal_source_counts.csv` | Supporting historical transcription evidence |
| `sources/*_2023_Table_12.txt` | Text extracts from the official 2023 tables, preserving PDF page breaks |
| `census_sources.json` | Source metadata used by the builder |
| `modern_district_crosswalk.json` | Explicit census-unit composition of reconstructed districts |
| `literacy_explorer_data.json`, `literacy_explorer_rates.csv` | Generated full map dataset |
| `published_2023_census_districts.json` | Original published districts, kept separate from reconstructed map districts |
| `*_coverage_audit.csv`, `*_verification.json` | Coverage and reconciliation evidence |

After changing inputs, run from the repository root with Python 3:

```sh
python3 scripts/build_literacy_explorer.py
python3 scripts/validate.py
```

The builder updates the JSON, CSV, modern reconciliation outputs and embedded map data. It checks count and percentage identities and the non-overlapping composition of split districts. It does not regenerate the historical transcription audits or the Excel workbooks. Keep affected evidence consistent with your correction.

`tables/Literacy_1931_2023.xlsx` is a reviewed export of the full dataset. If you can update it, preserve its formulas, numeric types, sources and coverage notes. If you cannot, identify the affected records in the PR so the maintainer can refresh it before merging. Do not present a stale workbook as an updated export.

## Correct map geography or behaviour

Read [MAP_REQUIREMENTS.txt](MAP_REQUIREMENTS.txt) first. Keep the whole Kashmir region included in every year view, swipe position and export, regardless of statistical coverage. Retain regional labels and distinguish geographic context from a census reporting area.

The standalone HTML contains the map's JavaScript, styles and embedded geometry. The additional Kashmir context is stored in `outputs/map_context/`. If those source features change, run:

```sh
python3 scripts/build_kashmir_context.py
python3 scripts/validate.py
```

Open the map locally and check the default 50% swipe, both ends of the swipe, area selection, all three literacy measures, a narrow screen and data downloads. Explain any boundary change with its source and date. Keep existing source attribution.

## Pull request contents

- Describe the correction and why it is needed.
- Cite the source and exact table/page or map edition.
- Identify affected files, areas, years, sex categories and age bases.
- State which checks you ran and whether the Excel export needs refreshing.

Submit only material relevant to the map or tables. Exclude personal files, credentials, generated previews, dependency folders and unrelated website assets.
