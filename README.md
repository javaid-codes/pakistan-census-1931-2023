# Pakistan census map and tables, 1931–2023

A downloadable census map and Excel tables for studying literacy across 1931 and 2023. Corrections, better transcriptions and boundary improvements are welcome through pull requests.

## Download and use

[Download everything as a ZIP](https://github.com/javaid-codes/pakistan-census-1931-2023/archive/refs/heads/main.zip), extract it, and open **Pakistan_District_Comparison.html** in a browser. The map runs locally. Keep the folders together so its data-download links work. Source PDFs open online.

The default view lets you swipe between years on the same map. Select an area and choose overall, male or female literacy. GitHub displays the HTML source; download it to use the interactive map.

| File | Contents |
| --- | --- |
| [Interactive map](Pakistan_District_Comparison.html) | Historical and current outlines, literacy figures, sources and downloads |
| [Literacy, 1931 and 2023](tables/Literacy_1931_2023.xlsx) | 639 overall, male and female observations for 213 census areas, with counts, rates, sources and coverage notes |
| [Punjab, 1931, Part II](tables/Census_1931_Punjab_Part_II.xlsx) | Digitised statistical tables, 60 worksheets |
| [NWFP, 1931, Part II](tables/Census_1931_NWFP_Part_II.xlsx) | Digitised statistical tables, 46 worksheets |
| [Bombay Presidency and Sindh, 1931, Part II](tables/Census_1931_Bombay_Sindh_Part_II.xlsx) | Digitised statistical tables, 55 worksheets |
| [Literacy CSV](outputs/literacy_1931_2023/literacy_explorer_rates.csv) | The map's figures in a format suitable for analysis and review |
| [Data and source metadata](outputs/literacy_1931_2023/literacy_explorer_data.json) | Counts, rates, provenance, missing areas and calculation notes |

The three historical volumes retain their existing transcription notes and checks. They are transcriptions of source publications, and corrections should cite the relevant scan and page.

## Coverage and interpretation

- Figures are available for **68 of 75 historical areas** and **145 of 169 current mapped districts**. The seven historical gaps and 24 AJK/GB gaps are recorded explicitly. A missing figure is not zero.
- The map includes the whole Kashmir region: AJK, Gilgit-Baltistan, Indian-administered Jammu and Kashmir and Ladakh, Siachen, Aksai Chin and Shaksgam. Five additional regional outlines provide geographic context without assigned literacy rates. These remain visible in every year view and swipe position.
- Most rates cover people aged 10 and over. Some 1931 records use all ages. The age basis is saved with each record.
- The interval is **92 years**. Modern polygons use a March 2026 boundary snapshot, while modern literacy counts come from the 2023 census. Historical outlines are approximate and also extend into present-day India.
- Eighteen modern district records are calculated from complete census units. Counts reconcile to nine original parent districts. Original published totals are retained separately to avoid confusing them with reconstructed districts.
- Historical and modern boundaries are not matched precisely. District centres inside an old outline are spatial candidates, not a verified administrative lineage. Do not interpret the displayed rates as change for an identical territory.
- The 2023 overall count includes transgender persons. Male and female counts alone may therefore differ from the overall count. The 1931 Hazara record includes Amb and Phulra, also drawn as Feudal Tanawal; those areas must not be double-counted.

See [coverage and method notes](outputs/literacy_1931_2023/coverage_audit_notes.txt), [source attribution](ATTRIBUTION.md) and [map requirements](MAP_REQUIREMENTS.txt).

## Contribute

Fork this repository, make a focused correction, and open a pull request. Include the source, table, page, affected area/year and the old and corrected values. You can also [open an issue](https://github.com/javaid-codes/pakistan-census-1931-2023/issues) with evidence for a correction.

[CONTRIBUTING.md](CONTRIBUTING.md) explains the input files, checks and spreadsheet updates. Pull requests belong here; this repository maintains the downloadable map and tables independently of the SAARA website.

Initial package: 4 December 2026. Map and data copied from SAARA revision `118a0fbcf248dfe118d686d22b46e238a84a9c30`; the literacy workbook was expanded to include all current map observations.
