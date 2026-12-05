"""Verify complete route coverage, unique H1, noindex, internal links and local assets."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin, urlparse, unquote
import argparse
import json
import re
import sys
import urllib.request
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
DIST=ROOT/'dist'
sys.stdout.reconfigure(encoding='utf-8')
parser=argparse.ArgumentParser()
parser.add_argument('--base-url')
args=parser.parse_args()
errors=[];checks=[];resources=set()
base=args.base_url or 'https://edsantos93.github.io/bayo-home/'
base_path=urlparse(base).path
routes={p.parent.relative_to(DIST).as_posix().replace('.','') for p in DIST.rglob('index.html')}
expected={p['path'].strip('/') for p in json.loads((ROOT/'content/source-discovery.json').read_text(encoding='utf-8'))['pages']}
if not expected.issubset(routes):errors.append({'missing_routes':sorted(expected-routes)})

def document_for(route):
    path=DIST/route/'index.html'
    if args.base_url:
        url=base+route+('/' if route else '')
        with urllib.request.urlopen(urllib.request.Request(url,headers={'Cache-Control':'no-cache'}),timeout=30) as r:
            return route,r.status,r.read().decode('utf-8')
    return route,200,path.read_text(encoding='utf-8')

with ThreadPoolExecutor(max_workers=4) as pool:
    documents=list(pool.map(document_for,sorted(routes)))

for route,status,html in documents:
    soup=BeautifulSoup(html,'html.parser')
    path=base+route+('/' if route else '')
    h1=soup.select('h1')
    if len(h1)!=1:errors.append({'route':route,'h1_count':len(h1)})
    for name in ['robots','googlebot']:
        tag=soup.select_one('meta[name='+name+']')
        if not tag or 'noindex' not in tag.get('content',''):errors.append({'route':route,'missing_noindex':name})
    ids=Counter(e['id'] for e in soup.select('[id]'))
    if any(n>1 for n in ids.values()):errors.append({'route':route,'duplicate_ids':[k for k,n in ids.items() if n>1]})
    if not soup.title or not soup.title.get_text(strip=True):errors.append({'route':route,'title':False})
    if not soup.select_one('meta[name=description]'):errors.append({'route':route,'description':False})
    canonical=soup.select_one('link[rel=canonical]')
    expected_canonical='https://edsantos93.github.io/bayo-home/'+route+('/' if route else '')
    if not canonical or canonical['href']!=expected_canonical:errors.append({'route':route,'canonical':str(canonical)})
    for tag in soup.select('a[href],img[src],script[src],link[href],video[src],source[src]'):
        attr='src' if tag.has_attr('src') else 'href'
        value=tag[attr]
        if value.startswith(('mailto:','tel:','data:')):continue
        target=urlparse(urljoin(path,value))
        if target.netloc!=urlparse(base).netloc:continue
        if not target.path.startswith(base_path):errors.append({'route':route,'outside_base':value});continue
        local=unquote(target.path[len(base_path):])
        file=DIST/local
        if target.path.endswith('/'):file=file/'index.html'
        if not file.is_file():errors.append({'route':route,'missing_local_target':value});continue
        if attr=='src' or tag.name=='link':resources.add(local)
        if target.fragment and file.suffix=='.html':
            linked=soup if file==DIST/route/'index.html' else BeautifulSoup(file.read_text(encoding='utf-8'),'html.parser')
            if not linked.find(id=target.fragment):errors.append({'route':route,'missing_anchor':value})
    for control in soup.select('[aria-controls]'):
        if not soup.find(id=control['aria-controls']):errors.append({'route':route,'aria_target':control['aria-controls']})
    for script in soup.select('script[type="application/ld+json"]'):
        try:json.loads(script.string)
        except Exception as error:errors.append({'route':route,'invalid_schema':str(error)})
    if soup.select('form[action]'):errors.append({'route':route,'unexpected_form_endpoint':True})
    choices={o.get('value',o.get_text(strip=True)) for o in soup.select('#service-select option')}
    for button in soup.select('[data-choice]'):
        if button['data-choice'] not in choices:errors.append({'route':route,'invalid_service_choice':button['data-choice']})
    checks.append({'route':'/'+route+('/' if route else ''),'status':status,'h1':h1[0].get_text(' ',strip=True) if h1 else '',
      'words':len(soup.select_one('main').get_text(' ',strip=True).split()),'noindex':True})

# Preserve every validated home heading and paragraph, while adding links to the internal pages.
approved=BeautifulSoup((ROOT/'content/home-approved.html').read_text(encoding='utf-8'),'html.parser')
home=BeautifulSoup((DIST/'index.html').read_text(encoding='utf-8'),'html.parser')
normalize=lambda text:re.sub(r'\s+',' ',text).strip()
actual=normalize(home.select_one('main').get_text(' ',strip=True))
for original in approved.select('main h1,main h2,main h3,main p'):
    text=normalize(original.get_text(' ',strip=True))
    if text and text not in actual:errors.append({'approved_home_content_missing':text})

for asset in DIST.rglob('*.css'):
    for value in re.findall(r'url\([\'\"]?([^\)\'\"]+)',asset.read_text(encoding='utf-8')):
        if value.startswith(('http','data:')):continue
        if not (asset.parent/value).is_file():errors.append({'css_asset_missing':str(asset),'url':value})

if args.base_url:
    def check_asset(path):
        with urllib.request.urlopen(base+path,timeout=30) as response:
            return {'path':path,'status':response.status}
    with ThreadPoolExecutor(max_workers=4) as pool:asset_checks=list(pool.map(check_asset,sorted(resources)))
else:asset_checks=[{'path':p,'exists':True} for p in sorted(resources)]

report={'base_url':base,'mode':'public' if args.base_url else 'local','original_routes':len(expected),
 'rendered_routes':len(routes),'checks':checks,'assets':asset_checks,'errors':errors}
output=ROOT/'qa'/('public-site-verification.json' if args.base_url else 'local-site-verification.json')
output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'mode':report['mode'],'original_routes':len(expected),'rendered_routes':len(routes),
 'assets':len(asset_checks),'errors':errors},ensure_ascii=False,indent=2))
if errors:sys.exit(1)
