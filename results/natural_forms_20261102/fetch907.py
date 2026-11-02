"""Public sources only. No card computation."""
from pathlib import Path
import urllib.request,json,hashlib,datetime
P=Path(__file__).resolve().parent;G=P/'generated';G.mkdir(exist_ok=True)
def fetch(url):
    req=urllib.request.Request(url,headers={'User-Agent':'Noita-public-document-research907'})
    with urllib.request.urlopen(req,timeout=60)as r:return r.read()
commit=json.loads(fetch('https://api.github.com/repos/scrollmapper/bible_databases/commits/master'))['sha']
bs={}
for lang,file in [('en','KJV'),('fi','FinBiblia')]:
    url=f'https://raw.githubusercontent.com/scrollmapper/bible_databases/{commit}/formats/json/{file}.json'
    raw=fetch(url);p=G/(file+'.json');p.write_bytes(raw)
    data=json.loads(raw)
    bs[lang]=dict(url=url,source_repository='https://github.com/scrollmapper/bible_databases',commit=commit,file=file,path=str(p),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),schema=list(data),translation=data.get('translation'))
    print(lang,list(data),str(data)[:700],flush=True)
(P/'BOOKS.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sources':bs,'menu_sha256':hashlib.sha256((P/'GENRES.md').read_bytes()).hexdigest()},indent=2)+'\n')
