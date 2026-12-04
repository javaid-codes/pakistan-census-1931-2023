"""Build the full Kashmir context layer without altering either census atlas."""
from pathlib import Path
import hashlib
import json
import re

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/map_context'
source=OUT/'sources/natural_earth_kashmir_source.geojson'
data=json.loads(source.read_text())
by_code={f['properties']['BRK_A3']:f for f in data['features']}

def polygons(g):
    return [g['coordinates']] if g['type']=='Polygon' else g['coordinates']

def within_ring(point,ring):
    x,y=point;inside=False
    for a,b in zip(ring,ring[1:]+ring[:1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:inside=not inside
    return inside

def inside(point,g):
    return any(within_ring(point,p[0]) and not any(within_ring(point,h) for h in p[1:]) for p in polygons(g))

specs=[
    ('B05','Jammu & Kashmir and Ladakh','Indian-administered portions',[76.0,34.0],
     'Jammu Kashmir Valley Srinagar Leh Kargil Ladakh occupied kashmir Indian occupied Kashmir'),
    ('B07','Aksai Chin','Chinese-administered area',[79.0,35.0],'Aksai Chin eastern Ladakh'),
    ('B06','Shaksgam Valley','Chinese-administered area',[76.7,36.0],'Shaksam Shaksgam Trans Karakoram Tract'),
    ('B03','Demchok','Indian-administered area in the source',[79.4,32.9],'Demchok Ladakh'),
    ('B45','Siachen Glacier','Siachen area',[77.2,35.4],'Siachen Saltoro glacier')
]
features=[]
for code,name,administration,anchor,aliases in specs:
    original=by_code[code]
    geometry=original['geometry']
    points=[pt for poly in polygons(geometry) for ring in poly for pt in ring]
    bbox=[min(p[0] for p in points),min(p[1] for p in points),max(p[0] for p in points),max(p[1] for p in points)]
    if not inside(anchor,geometry):
        # Find an interior point on a horizontal scanline, preserving all vertices.
        choices=[]
        for ratio in [.5,.35,.65,.2,.8]:
            y=bbox[1]+ratio*(bbox[3]-bbox[1])
            xs=[]
            for poly in polygons(geometry):
                for ring in poly:
                    for a,b in zip(ring,ring[1:]+ring[:1]):
                        if (a[1]>y)!=(b[1]>y):xs.append(a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1]))
            xs.sort()
            for left,right in zip(xs,xs[1:]):
                point=[(left+right)/2,y]
                if inside(point,geometry):choices.append((right-left,point))
        assert choices,name
        anchor=max(choices)[1]
    assert inside(anchor,geometry),name
    features.append({'type':'Feature','properties':{
        'name':name,'source_name':original['properties']['BRK_NAME'],'source_code':code,
        'region':'Kashmir region','administration':administration,'aliases':aliases,
        'representative_point':anchor,'data_status':'Geographic context; no joined 1931 or 2023 literacy figure',
        'note':'Included in every map view and export. This regional outline is geographic context, not a census district or a verified 1931 boundary.'},
        'bbox':bbox,'geometry':geometry})
payload={'type':'FeatureCollection','metadata':{
    'title':'Full Kashmir region: additional geographic context',
    'saved_date':'2026-12-04','source':'Natural Earth, Admin 0 - Breakaway, Disputed Areas, 1:10m',
    'source_url':'https://www.naturalearthdata.com/downloads/10m-cultural-vectors/10m-admin-0-breakaway-disputed-areas/',
    'source_download_url':data['metadata']['source_download_url'],
    'source_version_commit':data['metadata']['source_version_commit'],
    'source_subset_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
    'license':'Public domain',
    'geography_note':'Adds Jammu and Kashmir including Ladakh, Demchok, Siachen, Aksai Chin and Shaksgam to the existing Azad Jammu and Kashmir and Gilgit-Baltistan map. Context features do not increase the census district counts. Generalized Natural Earth outlines can differ from the WFP district outlines at their shared edges.',
    'geometry_note':'Source geometries are retained unchanged. No census rates or populations are assigned to this context layer.'},'features':features}
(OUT/'kashmir_context.geojson').write_text(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n')
target=ROOT/'Pakistan_District_Comparison.html'
html=target.read_text()
embedded=json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
updated,count=re.subn(r'(<script type="application/json" id="kashmir-context">).*?(</script>)',lambda m:m.group(1)+embedded+m.group(2),html,count=1,flags=re.S)
if count:target.write_text(updated)
print(json.dumps({'context_features':len(features),'names':[f['properties']['name'] for f in features]},indent=2))
