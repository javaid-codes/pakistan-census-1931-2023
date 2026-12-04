"""Check the shared data and its embedded map copy using only Python's stdlib."""
from pathlib import Path
import csv
import json
import math
import re

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'outputs/literacy_1931_2023'
html = (ROOT / 'Pakistan_District_Comparison.html').read_text()

def embedded(identifier):
    match = re.search(r'<script[^>]*id="' + identifier + r'"[^>]*>(.*?)</script>', html, re.S)
    assert match, f'Missing embedded {identifier}'
    return json.loads(match.group(1))

data = json.loads((DATA / 'literacy_explorer_data.json').read_text())
assert embedded('literacy-data') == {k: data[k] for k in ['records', 'sources', 'coverage', 'missing']}
atlas = embedded('atlas')
context = json.loads((ROOT / 'outputs/map_context/kashmir_context.geojson').read_text())
assert embedded('kashmir-context') == context
assert len(context['features']) >= 5, 'Retain the full Kashmir regional context'
assert len({r['id'] for r in data['records']}) == len(data['records'])
assert not ({r['id'] for r in data['records']} & {r['id'] for r in data['missing']})
for year, layer in [(1931, 'h'), (2023, 'm')]:
    available = sum(r['census_year'] == year for r in data['records'])
    missing = sum(r['census_year'] == year for r in data['missing'])
    assert available == data['coverage'][str(year)]
    assert available + missing == len(atlas[layer]['a'])

expected = {}
for record in data['records']:
    assert record['source_id'] in data['sources']
    assert record['age_basis'] in ['10+', 'All ages']
    for sex in ['overall', 'male', 'female']:
        measure = record['measures'][sex]
        p, n = measure['population'], measure['literate']
        assert p > 0 and 0 <= n <= p, (record['id'], sex)
        calculated = 100 * n / p
        assert math.isclose(calculated, measure['rate_pct_from_counts'], abs_tol=1e-8)
        published = measure.get('published_rate_pct')
        if published is not None:
            assert abs(calculated - published) < 0.00501
            assert measure['rate_pct'] == published
        else:
            assert math.isclose(calculated, measure['rate_pct'], abs_tol=1e-8)
        expected[(record['id'], sex)] = measure
with (DATA / 'literacy_explorer_rates.csv').open(encoding='utf-8-sig', newline='') as f:
    rows = list(csv.DictReader(f))
assert len(rows) == len(expected)
assert len({(r['id'], r['sex']) for r in rows}) == len(expected)
for row in rows:
    measure = expected[(row['id'], row['sex'])]
    for key in ['population', 'literate', 'rate_pct', 'rate_pct_from_counts']:
        assert math.isclose(float(row[key]), measure[key], abs_tol=1e-9)

for name in ['Literacy_1931_2023.xlsx', 'Census_1931_Punjab_Part_II.xlsx',
             'Census_1931_NWFP_Part_II.xlsx', 'Census_1931_Bombay_Sindh_Part_II.xlsx']:
    assert (ROOT / 'tables' / name).is_file(), f'Missing workbook: {name}'
print(f'Validated {len(data["records"])} census records, {len(rows)} observations, '
      f'{len(data["missing"])} documented gaps and {len(context["features"])} context regions.')
