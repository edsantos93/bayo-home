"""Capture the public Bayo page inventory; never accesses authenticated WordPress."""
import concurrent.futures
import hashlib
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'qa/source'
SOURCE.mkdir(parents=True, exist_ok=True)
sys.stdout.reconfigure(encoding='utf-8')

def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0 (Bayo redesign inventory)'})
    with urllib.request.urlopen(req, timeout=30) as response:
        return response.status, response.url, response.read()

pages=[]
page_number=1
while True:
    _,_,body=fetch('https://bayo.com.br/wp-json/wp/v2/pages?per_page=100&status=publish&page='+str(page_number))
    batch=json.loads(body)
    pages.extend(batch)
    if len(batch)<100:break
    page_number+=1
(SOURCE/'pages.txt').write_text(json.dumps(pages,ensure_ascii=False),encoding='utf-8')
known = {urllib.parse.urlparse(p['link']).path for p in pages}

def capture(page):
    path = urllib.parse.urlparse(page['link']).path
    filename = page['slug'] + '.html'
    result = {'id':page['id'], 'slug':page['slug'], 'path':path, 'source_url':page['link'],
              'title':BeautifulSoup(page['title']['rendered'],'html.parser').get_text(),
              'modified':page['modified'], 'content_html':page['content']['rendered']}
    try:
        status, final, data = fetch(page['link'])
        (SOURCE/filename).write_bytes(data)
        result.update(status=status, resolved_url=final, html_sha256=hashlib.sha256(data).hexdigest())
        soup = BeautifulSoup(data, 'html.parser')
        result['canonical'] = (soup.select_one('link[rel=canonical]') or {}).get('href')
        result['links'] = sorted({a['href'] for a in soup.select('a[href]')})
    except Exception as error:
        result.update(status=None,error=str(error),links=[])
    return result

with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    records = list(pool.map(capture,pages))

candidate_paths = set()
for record in records:
    for link in record['links']:
        parsed = urllib.parse.urlparse(urllib.parse.urljoin(record['source_url'],link))
        if parsed.hostname not in {'bayo.com.br','www.bayo.com.br'}:
            continue
        if parsed.path.startswith(('/wp-content/','/wp-json/','/wp-admin/','/wp-includes/')):
            continue
        if parsed.path not in known and parsed.path not in {'','/'}:
            candidate_paths.add(parsed.path)

def check(path):
    try:
        status, resolved, body = fetch('https://bayo.com.br'+path)
        return {'path':path,'status':status,'resolved_url':resolved,'bytes':len(body)}
    except urllib.error.HTTPError as error:
        return {'path':path,'status':error.code}
    except Exception as error:
        return {'path':path,'error':str(error)}

with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    extra = list(pool.map(check,sorted(candidate_paths)))

(ROOT/'content/source-pages.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(ROOT/'content/source-discovery.json').write_text(json.dumps({'captured_at':'2026-12-05','rest_total':len(pages),
    'posts_total':0,'sitemap_total':31,'additional_link_checks':extra,
    'pages':[{'id':r['id'],'path':r['path'],'status':r['status'],'resolved_url':r.get('resolved_url')} for r in records]},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'pages':len(records),'statuses':[(r['path'],r['status'],r.get('resolved_url')) for r in records], 'additional_links':extra},ensure_ascii=False,indent=2))
