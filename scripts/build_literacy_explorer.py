"""Build a general map data registry from the census tables already saved locally."""
from pathlib import Path
import csv
import json
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'outputs/literacy_1931_2023'
research = json.loads((OUT/'census_sources.json').read_text())
sources = dict(research['sources'])
historical = json.loads((OUT/'historical_literacy_records.json').read_text())
sources.update(historical['sources'])
for file_prefix,province,source_id,url_part in [
    ('KP','Khyber Pakhtunkhwa','kp_2023','kp_districts'),
    ('Sindh','Sindh','sindh_2023','sindh_districts'),
    ('Islamabad','Islamabad Capital Territory','islamabad_2023','islamabad')]:
    sources[source_id]={
        'title':f'Pakistan Census 2023, {province}, Table 12: Literacy rate, enrolment and out of school population',
        'pdf_path':f'sources/{file_prefix}_2023_Table_12.pdf',
        'text_path':f'sources/{file_prefix}_2023_Table_12.txt',
        'url':f'https://www.pbs.gov.pk/wp-content/uploads/census_tables/tables/table_12_{url_part}.pdf',
        'verification':'District total-localities row extracted from the official PDF. All four sex counts reconcile; reported percentages checked against counts.'}

records=[]
units=[]
crosswalk=json.loads((OUT/'modern_district_crosswalk.json').read_text())
split_parents={(r['province'],r['parent_census_district']) for r in crosswalk['splits']}
issues=[]
def make_record(area,province,year,basis,pop,lit,source,page=None,printed=None,published=None,verification=''):
    row={
        'id': f'{year}|{province}|{area}', 'area':area, 'province':province,
        'census_year':year, 'age_basis':basis,
        'source_id':source,'source_pdf_page_1based':page,'source_printed_page':printed,
        'verification':verification,
        'boundary_match_verified':False,
        'measures':{},
    }
    for i,sex in enumerate(['overall','male','female']):
        assert 0<=lit[i]<=pop[i] and pop[i]>0,(area,sex,pop,lit)
        rate=100*lit[i]/pop[i]
        if published:
            assert abs(rate-published[i])<0.00501,(area,sex,rate,published[i])
        row['measures'][sex]={
            'population':pop[i],'literate':lit[i],
            'rate_pct':published[i] if published else round(rate,9),
            'published_rate_pct':published[i] if published else None,
            'rate_pct_from_counts':round(rate,9),
        }
    return row

for file_prefix,province,source_id in [
    ('Punjab','Punjab','punjab_2023'),('Balochistan','Balochistan','balochistan_2023'),
    ('KP','Khyber Pakhtunkhwa','kp_2023'),('Sindh','Sindh','sindh_2023'),
    ('Islamabad','Islamabad Capital Territory','islamabad_2023')]:
    pages=(OUT/f'sources/{file_prefix}_2023_Table_12.txt').read_text().split('\f')
    parent=None
    for pg,page in enumerate(pages,1):
        lines=page.splitlines()
        for i,line in enumerate(lines):
            heading=line.strip()
            match=re.fullmatch(r'([A-Z][A-Z ./()\-]+) (DISTRICT|TEHSIL|SUB-TEHSIL|SUB-DIVISION)',heading)
            if not match and heading!='MALAKAND PROTECTED AREA':continue
            name=match.group(1).title() if match else 'Malakand Protected Area'
            kind=match.group(2) if match else 'DISTRICT'
            if kind=='DISTRICT':parent=name
            elif (province,parent) not in split_parents:continue
            fields={}
            following_lines=lines[i+1:]+(pages[pg].splitlines() if pg<len(pages) else [])
            for following in following_lines[:30]:
                if re.fullmatch(r'[A-Z][A-Z ./()\-]+ (DISTRICT|TEHSIL|SUB-TEHSIL|SUB-DIVISION)',following.strip()):break
                for prefix in ['Population >=10','Literate >=10','Literate %']:
                    if following.strip().startswith(prefix):
                        fields[prefix]=[0 if token=='-' else float(token.replace(',',''))
                                        for token in following.strip()[len(prefix):].split()[:4]]
                if len(fields)==3:break
            assert len(fields)==3,(name,pg,fields)
            pop=list(map(int,fields['Population >=10']))
            lit=list(map(int,fields['Literate >=10']))
            assert pop[0]==sum(pop[1:]) and lit[0]==sum(lit[1:]),name
            record=make_record(name,province,2023,'10+',pop,lit,source_id,page=pg,
                               published=fields['Literate %'],verification='Official PDF extraction; reported percentages and sex totals reconciled to counts.')
            record['other_sex_counts']={'category':'Transgender','population':pop[3],'literate':lit[3]}
            record['record_kind']='published_district' if kind=='DISTRICT' else 'published_subdistrict'
            record['source_unit_type']=kind
            record['parent_census_district']=parent
            if kind=='DISTRICT':records.append(record)
            else:units.append(record)

# Preserve published districts independently of the reconstructed map districts.
# Each split partitions its parent exactly, with no repeated or unassigned units.
published_records=records.copy()
sources.update(crosswalk['sources'])
reconciliations=[]
component_rows=[]
for split in crosswalk['splits']:
    province,parent=split['province'],split['parent_census_district']
    control=next(r for r in published_records if r['province']==province and r['area']==parent)
    candidates={r['area']:r for r in units if r['province']==province and r['parent_census_district']==parent}
    assigned=[name for names in split['districts'].values() for name in names]
    assert len(assigned)==len(set(assigned)),(parent,'overlapping assignments')
    assert set(assigned)==set(candidates),(parent,'unassigned or unknown units',set(assigned)^set(candidates))
    def counts(r,field):
        return [r['measures'][sex][field] for sex in ['overall','male','female']]+[r['other_sex_counts'][field]]
    for field in ['population','literate']:
        actual=[sum(counts(r,field)[i] for r in candidates.values()) for i in range(4)]
        assert actual==counts(control,field),(parent,field,actual,counts(control,field))
    records.remove(control)
    for area,names in split['districts'].items():
        components=[candidates[name] for name in names]
        pop=[sum(counts(r,'population')[i] for r in components) for i in range(4)]
        lit=[sum(counts(r,'literate')[i] for r in components) for i in range(4)]
        pages_used=sorted({r['source_pdf_page_1based'] for r in components})
        verification='Calculated as 100 × summed literate population / summed population aged 10+, separately by sex. All component counts reconcile to the published parent district; no rates are averaged.'
        r=make_record(area,province,2023,'10+',pop,lit,control['source_id'],page=pages_used[0],verification=verification)
        r.update(record_kind='derived_district',source_pdf_pages_1based=pages_used,
            parent_census_district=parent,source_units=names,
            administrative_sources=split['administrative_sources'],
            source_components=[{'area':u['area'],'unit_type':u['source_unit_type'],'pdf_page':u['source_pdf_page_1based']} for u in components],
            note=('Calculated from 2023 census units: '+', '.join(names)+'. '+split.get('note','')).strip())
        if area=='Lasbela':
            r['note']+=' The 2026 map also notes two union councils transferred from Khuzdar; those later transfers are not allocated by this calculation.'
        r['other_sex_counts']={'category':'Transgender','population':pop[3],'literate':lit[3]}
        records.append(r)
        for unit in components:
            for sex in ['overall','male','female']:
                component_rows.append(dict(province=province,parent_census_district=parent,map_district=area,
                    census_unit=unit['area'],unit_type=unit['source_unit_type'],sex=sex,
                    **unit['measures'][sex],source_id=unit['source_id'],pdf_page=unit['source_pdf_page_1based']))
            component_rows.append(dict(province=province,parent_census_district=parent,map_district=area,
                census_unit=unit['area'],unit_type=unit['source_unit_type'],sex='transgender',
                population=unit['other_sex_counts']['population'],literate=unit['other_sex_counts']['literate'],
                rate_pct='',published_rate_pct='',rate_pct_from_counts='',source_id=unit['source_id'],pdf_page=unit['source_pdf_page_1based']))
    reconciliations.append(dict(province=province,parent_census_district=parent,units=len(candidates),
        districts=list(split['districts']),population_by_sex=counts(control,'population'),
        literate_by_sex=counts(control,'literate'),all_checks_passed=True))

for province in {r['province'] for r in records}|{None}:
    old=[r for r in published_records if province is None or r['province']==province]
    new=[r for r in records if province is None or r['province']==province]
    for field in ['population','literate']:
        assert [sum(counts(r,field)[i] for r in old) for i in range(4)]==[sum(counts(r,field)[i] for r in new) for i in range(4)],(province,field)
(OUT/'modern_reconstruction_verification.json').write_text(json.dumps({
    'saved_date':'2026-12-03','published_districts':len(published_records),'map_districts':len(records),
    'sex_order':['overall','male','female','transgender'],'parent_reconciliations':reconciliations,
    'national_and_provincial_counts_preserved':True},indent=2)+'\n')
(OUT/'published_2023_census_districts.json').write_text(json.dumps({'sources':sources,'records':published_records},indent=2)+'\n')
with (OUT/'modern_reconstruction_source_counts.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(component_rows[0]),lineterminator='\n');writer.writeheader();writer.writerows(component_rows)

records.extend(historical['records'])

original_html=(ROOT/'Pakistan_District_Comparison.html').read_text()
atlas=json.loads(re.search(r'<script\s[^>]*\bid=[\"\x27]atlas[\"\x27][^>]*>(.*?)</script>',original_html,re.S).group(1))
normal=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
modern_aliases={
    'Lower Chitral':'Chitral Lower','Upper Chitral':'Chitral Upper',
    'Lower Dir':'Dir Lower','Upper Dir':'Dir Upper',
    'Lower Kohistan':'Kohistan Lower','Upper Kohistan':'Kohistan Upper',
    'Malakand Protected Area':'Malakand',
}
for record in records:
    layer='h' if record['census_year']==1931 else 'm'
    map_name=modern_aliases.get(record['area'],record['area']) if layer=='m' else record['area']
    matches=[f for f in atlas[layer]['a'] if normal(f['n'])==normal(map_name) and f['p']==record['province']]
    assert len(matches)<=1,record
    record['map_area']=matches[0]['n'] if matches else None
    if matches:record['existing_map_note']=matches[0].get('s','')

missing=list(historical['missing'])
modern_audit=[]
modern_index={(r['province'],r['map_area']):r for r in records if r['census_year']==2023 and r['map_area']}
modern_source_ids={'Punjab':'punjab_2023','Balochistan':'balochistan_2023','Sindh':'sindh_2023',
    'Khyber Pakhtunkhwa':'kp_2023','Islamabad Capital Territory':'islamabad_2023'}
for f in atlas['m']['a']:
    r=modern_index.get((f['p'],f['n']))
    if r:
        row=dict(area=f['n'],province=f['p'],status='Available',census_area=r['area'],
            overall_pct=r['measures']['overall']['rate_pct'],male_pct=r['measures']['male']['rate_pct'],
            female_pct=r['measures']['female']['rate_pct'],source_id=r['source_id'],reason=r.get('note','2023 census reporting unit; current map boundary match remains unverified.'))
    else:
        outside=f['p'] in ['Azad Jammu and Kashmir','Gilgit-Baltistan']
        reason=('The PBS 2023 detailed district tables used here cover the four provinces and Islamabad. They do not include this region. A figure from another year has not been substituted.' if outside else
            'This current map district is not a separate reporting unit in the published 2023 Table 12 district file. A parent district rate has not been assigned to the smaller outline.')
        if f['n'].startswith('South Waziristan'):
            reason='The 2023 table reports one South Waziristan district. The map has separate Lower and Upper districts; the combined rate cannot be assigned to either without a verified breakdown.'
        gap=dict(id=f"2023|{f['p']}|{f['n']}",area=f['n'],province=f['p'],census_year=2023,
            status='outside_source_coverage' if outside else 'different_reporting_unit',
            label='Outside 2023 table coverage' if outside else 'No separate 2023 rate',reason=reason,
            source_id=modern_source_ids.get(f['p']),source_url='https://www.pbs.gov.pk/census/')
        missing.append(gap)
        row=dict(area=f['n'],province=f['p'],status=gap['label'],census_area='',overall_pct='',male_pct='',female_pct='',source_id=gap['source_id'],reason=reason)
    modern_audit.append(row)
with (OUT/'modern_coverage_audit.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(modern_audit[0]),lineterminator='\n');writer.writeheader();writer.writerows(modern_audit)

assert len({r['id'] for r in records})==len(records)
payload={
    'schema_version':'2.1','title':'Pakistan literacy explorer data','saved_date':'2026-12-03',
    'sources':sources,'records':records,'withheld':issues,'missing':missing,
    'coverage':{
        '1931':sum(r['census_year']==1931 for r in records),
        '2023':sum(r['census_year']==2023 and r['map_area'] is not None for r in records),
        '1931_mapped_total':len(atlas['h']['a']), '2023_mapped_total':len(atlas['m']['a']),
        '2023_census_records':len(published_records),
        '2023_derived_records':sum(r.get('record_kind')=='derived_district' for r in records),
        'notes':'Every mapped area audited. Historical coverage uses Punjab, NWFP, Sindh and Baluchistan census tables. Modern coverage uses official 2023 Table 12 files for all four provinces and Islamabad. Remaining gaps carry specific coverage or geography explanations.',
    },
    'geography_note':'Modern polygons are from the 2026 map. Eighteen districts are calculated from explicit, non-overlapping groups of 2023 census units; their nine parent district counts reconcile exactly. Other records retain published reporting areas. Polygon matches and later small boundary transfers remain unverified. No exact historical gain is calculated.',
    'relationship_note':'The map can show modern district centres within a historical outline. These are spatial candidates, not a verified administrative lineage.',
    'rate_unit':'Percent on a 0–100 scale. Missing records remain missing, never zero.',
}
(OUT/'literacy_explorer_data.json').write_text(json.dumps(payload,indent=2,ensure_ascii=False)+'\n')
csv_rows=[]
for r in records:
    for sex,m in r['measures'].items():
        csv_rows.append({**{k:r[k] for k in ['id','area','province','census_year','age_basis']},'sex':sex,**m,
                        'source_id':r['source_id'],'source_url':sources[r['source_id']].get('url'),
                        'pdf_page':r['source_pdf_page_1based'],'printed_page':r['source_printed_page'],
                        'map_area':r['map_area'],'boundary_match_verified':False,'verification':r['verification'],
                        'record_kind':r.get('record_kind','historical_census'),
                        'parent_census_district':r.get('parent_census_district',''),
                        'source_units':'; '.join(r.get('source_units',[])),
                        'note':r.get('note','')})
with (OUT/'literacy_explorer_rates.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(csv_rows[0]),lineterminator='\n');writer.writeheader();writer.writerows(csv_rows)
embedded=json.dumps({k:payload[k] for k in ['records','sources','coverage','missing']},ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
updated,count=re.subn(r'(<script type="application/json" id="literacy-data">).*?(</script>)',
    lambda m:m.group(1)+embedded+m.group(2),original_html,count=1,flags=re.S)
assert count==1,'Expected one embedded literacy registry in the map'
(ROOT/'Pakistan_District_Comparison.html').write_text(updated)
print(json.dumps({'coverage':payload['coverage'],'withheld':issues,'sex_specific_rates':len(csv_rows),'unmatched_names':[r['area'] for r in records if not r['map_area']]},indent=2))
