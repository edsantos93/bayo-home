"""Download only public source assets and normalize responsive page media."""
import concurrent.futures
import hashlib
import io
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from bs4 import BeautifulSoup
from PIL import Image, ImageOps

ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'dist/assets/pages'
DEST.mkdir(parents=True,exist_ok=True)
sys.stdout.reconfigure(encoding='utf-8')
pages=json.loads((ROOT/'content/source-pages.json').read_text(encoding='utf-8'))
urls=set()
for page in pages:
    soup=BeautifulSoup(page['content_html'],'html.parser')
    for image in soup.select('img[src],video[src],source[src]'):
        urls.add(image['src'])

def public_url(url):
    parsed=urllib.parse.urlparse(url)
    if parsed.hostname in {'192.168.1.245','bayo.com.br','www.bayo.com.br'}:
        return 'https://bayo.com.br'+parsed.path
    raise ValueError('Asset outside the original public host: '+url)

def prepare(url):
    result={'source':url}
    try:
        public=public_url(url)
        filename=hashlib.sha256(public.encode()).hexdigest()[:12]
        result['public_source']=public
        data=urllib.request.urlopen(urllib.request.Request(public,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read()
        if urllib.parse.urlparse(public).path.lower().endswith(('.mp4','.webm')):
            name=filename+Path(urllib.parse.urlparse(public).path).suffix
            (DEST/name).write_bytes(data)
            result.update(path='assets/pages/'+name,bytes=len(data),kind='video')
        else:
            image=Image.open(io.BytesIO(data))
            image=ImageOps.exif_transpose(image)
            image.thumbnail((1400,1400),Image.Resampling.LANCZOS)
            name=filename+'.webp'
            image.save(DEST/name,'WEBP',quality=86,method=6)
            result.update(path='assets/pages/'+name,width=image.width,height=image.height,
                          bytes=(DEST/name).stat().st_size,kind='image')
    except Exception as error:
        result['error']=str(error)
    return result

with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    results=list(pool.map(prepare,sorted(urls)))
(ROOT/'content/media-manifest.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'assets':len(results),'downloaded':sum('path'in r for r in results),
    'errors':[r for r in results if 'error'in r]},ensure_ascii=False,indent=2))

# Host the same font families used in the approved home locally.
fonts={'dm-sans.ttf':'dmsans/DMSans[opsz,wght].ttf',
       'dm-serif.ttf':'dmserifdisplay/DMSerifDisplay-Regular.ttf',
       'dm-serif-italic.ttf':'dmserifdisplay/DMSerifDisplay-Italic.ttf',
       'dm-sans-OFL.txt':'dmsans/OFL.txt','dm-serif-OFL.txt':'dmserifdisplay/OFL.txt'}
for filename,source in fonts.items():
    url='https://raw.githubusercontent.com/google/fonts/main/ofl/'+urllib.parse.quote(source,safe='/')
    data=urllib.request.urlopen(url,timeout=30).read()
    if filename.endswith('.txt'):
        data=('\n'.join(line.rstrip() for line in data.decode('utf-8').splitlines())+'\n').encode('utf-8')
    (ROOT/'dist/assets'/filename).write_bytes(data)
print('Local DM Sans and DM Serif Display fonts prepared.')
from fontTools.ttLib import TTFont
for name in ['dm-sans','dm-serif','dm-serif-italic']:
    font=TTFont(ROOT/'dist/assets'/(name+'.ttf'))
    font.flavor='woff2'
    font.save(ROOT/'dist/assets'/(name+'.woff2'))
print('WOFF2 font assets prepared.')
