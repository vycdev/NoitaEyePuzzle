"""Public prose acquisition, with paragraph boundaries retained for puzzle plants."""
from cr1242_io import *
from cr1242_stage0 import dump
import urllib.request, urllib.parse, re, html, unicodedata

GEN=ROOT/'generated/cr1242'
BOOKS=GEN/'books'
BOOKS.mkdir(exist_ok=True)
UA='NoitaEyePuzzleResearch/1242 (public-domain text sampling; no account)'

def fetch(url,name):
    p=BOOKS/name
    if p.exists(): return read(p,'own cached public source')
    req=urllib.request.Request(url,headers={'User-Agent':UA})
    with urllib.request.urlopen(req,timeout=40) as f: b=f.read()
    p.write_bytes(b)
    record(p,'public source fetch '+url,b)
    return b

def norm(s):
    s=unicodedata.normalize('NFKD',s).upper()
    s=''.join(c for c in s if not unicodedata.combining(c))
    return re.sub('[^A-Z]+',' ',s).strip()

def ws(title):
    url='https://fi.wikisource.org/w/api.php?'+urllib.parse.urlencode(dict(action='parse',page=title,prop='text',format='json',formatversion=2))
    a=json.loads(fetch(url,'WS_'+title.replace('/','_')+'.json'))
    if 'error' in a: return dict(title=title,error=a['error'])
    h=a['parse']['text']
    ps=[html.unescape(re.sub('<[^>]+>','',x)) for x in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)]
    ps=[p for p in ps if len(norm(p))>=180 and len(p.split())>=25 and not p.lstrip().startswith('Tämä')]
    return dict(id='WS:'+title,title=title,url='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_')),
                paragraphs=[norm(p) for p in ps],raw_paragraphs=ps,
                fi_counts={w:sum(len(re.findall(r'\b'+w+r'\b',p.lower())) for p in ps) for w in ['ja','että','oli','hän','och','det']})

def pg(n):
    url=f'https://www.gutenberg.org/cache/epub/{n}/pg{n}.txt'
    s=fetch(url,f'PG{n}.txt').decode('utf-8-sig')
    title=re.search(r'^Title:\s*(.*)',s,re.M).group(1).strip()
    body=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n',s,maxsplit=1)[-1]
    body=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',body,maxsplit=1)[0]
    ps=[]
    for p in re.split(r'\n\s*\n',body):
        lines=p.splitlines()
        if len(norm(p))>=180 and len(p.split())>=30 and (not lines or sum(len(x.strip())<40 for x in lines)/len(lines)<.25): ps.append(p)
    return dict(id=f'PG:{n}',title=title,url=url,paragraphs=[norm(p) for p in ps],raw_paragraphs=ps)

if __name__=='__main__':
    checkpoint('stage0_sources')
    reserved=json.loads(read(GEN/'reserved.json','own reservation union'))
    choices=[]
    for lang, ids in [('FI',['Kauppa-Lopo','Salakari','Meren takaa','Sisarukset']),('EN',[75013,75019,75023,75025])]:
        for x in ids:
            try:
                b=ws(x) if lang=='FI' else pg(x)
                print(lang,x,b.get('title'),len(b.get('paragraphs',[])),b.get('fi_counts',{}),b.get('error'))
                if 'error' in b: continue
                title=' '.join(unicodedata.normalize('NFKC',b['title']).casefold().split())
                if title in reserved['titles'] or b['id'] in reserved['ids'] or (lang=='EN' and x in reserved['numeric']): raise ValueError('reserved title or exact ID')
                if len(b['paragraphs'])<10: continue
                b['language']=lang;b['role']='development' if sum(v['language']==lang for v in choices)<2 else 'held_back_gate'
                p=BOOKS/(b['id'].replace(':','_')+'_paragraphs.json')
                p.write_text(json.dumps(b,ensure_ascii=False))
                choices.append(dict(id=b['id'],title=b['title'],language=lang,role=b['role'],url=b['url'],path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),paragraphs=len(b['paragraphs']),eligible_180=sum(len(v)>=180 for v in b['paragraphs']),preview=b['raw_paragraphs'][0][:400],fi_counts=b.get('fi_counts')))
            except Exception as e: print('ERROR',lang,x,str(e))
    dump('SOURCE_CANDIDATES1242.json',dict(utc=utc(),sources=choices))
    print(json.dumps(choices,ensure_ascii=False,indent=2))
