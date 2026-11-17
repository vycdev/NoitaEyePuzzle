"""Prepare unused public prose and sealed synthetic CONFSEL1356 plants."""
from cs1356_common import *
import urllib.request,urllib.parse

def norm(value):
    value=html.unescape(urllib.parse.unquote(str(value))).replace('_',' ').lower();value=unicodedata.normalize('NFKD',value).encode('ascii','ignore').decode();return ' '.join(re.sub('[^a-z0-9]+',' ',value).split())
def external_pin(p):
    p=Path(p);b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def walk(x):
    if isinstance(x,dict):
        yield x
        for v in x.values():yield from walk(v)
    elif isinstance(x,list):
        for v in x:yield from walk(v)
def fetch(url,name):
    clock('source_fetch',True);path=G/'books'/name
    if not path.exists():
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (public prose puzzle research)'})
        with urllib.request.urlopen(req,timeout=20) as resp:raw=resp.read()
        path.write_bytes(raw);event('FETCH',dict(url=url,output=pin(path)))
    raw=path.read_bytes()
    try:return path,raw.decode('utf-8-sig')
    except UnicodeDecodeError:return path,raw.decode('iso-8859-1')
def pgbody(raw):
    lo=re.search(r'\*\*\*\s*START OF .*?\*\*\*',raw,re.I);hi=re.search(r'\*\*\*\s*END OF .*?\*\*\*',raw,re.I)
    assert lo and hi,'NO_PG_BODY_BOUNDARY'
    return raw[lo.end():hi.start()]
def source_audit():
    clock('source_audit_before');old=ROOT/'results/lnsrepair_1350_20261117';a=read(old/'SOURCE_AUDIT.json');works={b['id']:dict(b) for b in a['works']};metadata=[]
    for receipt in a['metadata']:
        assert pin(ROOT/receipt['path'])==receipt;metadata.append(receipt)
    # All historical chain source metadata was already normalized in1350.
    # Recheck its pins; never open historical answer folders or long-job clone.
    metadata.extend([pin(old/'SOURCE_AUDIT.json'),pin(old/'FRESH_SOURCES.json')])
    for b in read(old/'FRESH_SOURCES.json')['books']:
        assert pin(ROOT/b['body']['path'])==b['body'];h=hashlib.sha256(normalize((ROOT/b['body']['path']).read_text()).encode()).hexdigest();assert h==b['normalized_body_sha256']
        works[b['id']]=dict(id=b['id'],title=b['title'],url=b['url'],aliases=b['PG_aliases'],provider_links=b['provider_links'],normalized_body_sha256=h)
    lane=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2');external=[]
    for rel in ('results/rowpool_1348_20261117/FREEZE.json','results/rowgate_1351_20261117/PROTOCOL.json','results/rowgate_1351_20261117/SOURCES.json'):
        path=lane/rel;obj=read(path);rec=external_pin(path);external.append(rec);write(G/'inputs'/('external_'+Path(rel).parent.name+'_'+path.name),obj)
        hashes={v['id']:v['normalized_body_sha256'] for v in walk(obj) if 'id' in v and 'normalized_body_sha256' in v}
        for b in walk(obj):
            if not all(k in b for k in ('id','title')) or not ('url' in b or 'body' in b):continue
            if b['id'] in works:
                works[b['id']]['aliases']=sorted(set(works[b['id']].get('aliases',[])+b.get('PG_aliases',[])));continue
            h=b.get('normalized_body_sha256') or hashes.get(b['id'])
            if h is None:
                bp=Path(b['body']['path']);bp=bp if bp.is_absolute() else lane/bp
                # Only explicitly frozen public-body paths from1351 are read in another clone.
                assert '/generated/rw1351/books/' in str(bp),'NON_ALLOWLISTED_PUBLIC_BODY'
                assert external_pin(bp)['sha256']==b['body']['sha256'];h=hashlib.sha256(normalize(bp.read_text()).encode()).hexdigest()
            works[b['id']]=dict(id=b['id'],title=b['title'],title_aliases=b.get('title_aliases',[]),url=b.get('url',''),aliases=b.get('PG_aliases',[]),provider_links=b.get('provider_links',[]),normalized_body_sha256=h)
    dump('SOURCE_AUDIT',dict(works=list(works.values()),metadata=metadata,external_source_freezes=external,covered_steps=[1283,1298,1309,1316,1322,1326,1338,1343,1344,1345,1346,1348,1350,1351],external_scope='1348 freeze;1351 protocol and its exact public source metadata/bodies only; no run outputs',long_job_clone_opened=False))
    return list(works.values())
def reserve():
    clock('stage0c_sources_before',True);prior=source_audit();ids={b['id'] for b in prior};titles={norm(v) for b in prior for v in [b['title'],*b.get('title_aliases',[])]};aliases={int(x) for b in prior for x in b.get('aliases',[])};hashes={b['normalized_body_sha256'] for b in prior};links={norm(v) for b in prior for v in [b.get('url',''),*b.get('provider_links',[])]};books=[];attempts=[]
    for bid,lang in [(1895,'en'),(209,'en'),(13663,'fi'),(10480,'fi'),(16900,'fi'),(2885,'en')]:
        if sum(b['language']==lang for b in books)>=2:continue
        if 'PG:'+str(bid) in ids or bid in aliases:continue
        try:
            prefix='/'.join(str(bid)[:-1]);urls=[f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',f'https://gutenberg.pglaf.org/{prefix}/{bid}/{bid}-0.txt',f'https://gutenberg.pglaf.org/{prefix}/{bid}/{bid}-8.txt']
            for j,url in enumerate(urls):
                try:rawpin,raw=fetch(url,f'pg{bid}_{j}.txt');body=pgbody(raw);break
                except Exception as e:attempts.append(dict(id=bid,url=url,error=str(e)))
            else:raise RuntimeError('ALL_PUBLIC_MIRRORS_FAILED')
            head=raw[:re.search(r'\*\*\*\s*START OF',raw,re.I).start()];match=re.search(r'^Title:\s*(.+)',head,re.M)
            if match:
                title=match[1].strip();assert re.search(r'^Language:\s*'+('English' if lang=='en' else 'Finnish'),head,re.M|re.I),'LANGUAGE';mp=None
            else:
                import xml.etree.ElementTree as ET
                mp,meta=fetch(f'https://gutenberg.pglaf.org/cache/epub/{bid}/pg{bid}.rdf',f'pg{bid}.rdf')
                tree=ET.fromstring(meta);ns={'d':'http://purl.org/dc/terms/','r':'http://www.w3.org/1999/02/22-rdf-syntax-ns#','p':'http://www.gutenberg.org/2009/pgterms/'}
                ebook=tree.find('p:ebook',ns);assert ebook is not None and ebook.attrib['{'+ns['r']+'}about'].rstrip('/').endswith('/'+str(bid))
                title=ebook.findtext('d:title',namespaces=ns).strip();language=ebook.findtext('d:language/r:Description/r:value',namespaces=ns);assert language==lang,('LANGUAGE',language,lang)
                event('SOURCE_RECOVERY',dict(id=bid,issue='Public mirror omits metadata header; identify language/title from provider RDF outside prose body',metadata=pin(mp)))
            assert norm(title) not in titles;h=hashlib.sha256(normalize(body).encode()).hexdigest();assert h not in hashes and len(normalize(body))>=12000
            bp=G/'books'/f'fresh_{lang}{sum(b["language"]==lang for b in books)}.txt';bp.write_text(body)
            books.append(dict(id='PG:'+str(bid),title=title,language=lang,PG_aliases=[bid],provider_links=[f'https://www.gutenberg.org/ebooks/{bid}'],url=url,body=pin(bp),raw=pin(rawpin),metadata=pin(mp) if mp else None,normalized_body_sha256=h))
            ids.add('PG:'+str(bid));aliases.add(bid);titles.add(norm(title));hashes.add(h)
        except Exception as e:attempts.append(dict(id=bid,stage='accept',error=str(e)))
    assert len(books)==4,('FOUR_PUBLIC_SOURCES_REQUIRED',attempts)
    dump('FRESH_SOURCES',dict(books=books,attempts=attempts,alias_checked_by=['ID','normalized title','provider alias','normalized body SHA256'],audit=pin(R/'SOURCE_AUDIT.json')))
    dump('FRESH_GENERATION_FREEZE',dict(frozen_utc=utc(),family='L1249 identity/3cycle/two disjoint swaps; reset29,A27; emit then pull(T+1);readers supplied; names and moves unknown',lengths=L,prefix_counts=[43,45,51,44,59,54,52,52,49],cases=[dict(tag=f'fresh{i}_{lang}',language=lang,book_index=i%2,source_seed=1356003000000+i,key_seed=11356003000000+i,search_seed=1356004000+100*i) for i,lang in enumerate(['en','en','fi','fi'])],null_seed=1356005000,null_matched='fresh1_en',plain_seconds=1200,selector_LNS_seconds=1200,workers=2,numerical_threads=1,success='3of4>=1007/1027; legal all-nine exact physical decode/re-encryption; all residuals equivalent by two legal witnesses; matched suffix null uncertified and unreadable',solver_freeze='No recovery call before selector/method FREEZE.json is committed; generation frozen now, execution permitted only after both requested GO tests; not an unsupervised Eye gate.',pins=[pin(ROOT/s) for s in ('scripts/cs1356_common.py','scripts/cs1356_fresh.py','scripts/tq1283_common.py','scripts/tq1283_model.py','results/eyegeom_1279_20261110/EYE_GEOMETRY.json')],sources=pin(R/'FRESH_SOURCES.json')))
    checkpoint('freeze new public sources and generation before plants',extra=['scripts/cs1356_fresh.py'])
def generate():
    clock('stage0c_generate_before');f=read(R/'FRESH_GENERATION_FREEZE.json');books=read(R/'FRESH_SOURCES.json')['books'];defs(ROOT/'scripts/tq1283_model.py',{'Union','source'},globals());rows=[];packets={};roundtrips=[]
    for spec in f['cases']:
        b=[b for b in books if b['language']==spec['language']][spec['book_index']];assert pin(ROOT/b['body']['path'])==b['body'];pt,draws=source((ROOT/b['body']['path']).read_text(),spec['source_seed']);key,tries=keygen(spec['key_seed'],29);ct=encrypt(pt,key,29)
        assert physical(pt,key,29)==ct and decrypt(ct,key,29)==pt and legal(key,29)
        p=dict(n=29,a=27,language=spec['language'],readers=readers(29),ciphertext=ct,crib=[[x if t<k else None for t,x in enumerate(row)] for row,k in zip(pt,f['prefix_counts'])]);ans=dict(key=key,plaintext=pt,book=b['id'],source_seed=spec['source_seed'],key_seed=spec['key_seed'],draw_offsets=draws,rejection_attempts=tries);assert certificate(p,key,pt)
        ip=G/'inputs'/(spec['tag']+'.json');ap=G/'answers'/(spec['tag']+'.json');write(ip,p);write(ap,ans);packets[spec['tag']]=p;rows.append(dict(tag=spec['tag'],input=pin(ip),answer=pin(ap)));roundtrips.append(dict(tag=spec['tag'],characters=1027,legal=True,independent_roundtrip=True))
    p=json.loads(json.dumps(packets[f['null_matched']]));rng=random.Random(f['null_seed'])
    for cr,ct in zip(p['crib'],p['ciphertext']):
        k=next(i for i,x in enumerate(cr) if x is None);suffix=ct[k:]
        for _ in range(100000):
            rng.shuffle(suffix)
            if suffix[0]!=ct[k-1] and all(x!=y for x,y in zip(suffix,suffix[1:])):break
        else:raise RuntimeError('NULL_GENERATION_CAP')
        ct[k:]=suffix
    ip=G/'inputs/fresh_null_en.json';write(ip,p);rows.append(dict(tag='fresh_null_en',input=pin(ip),matched_to=f['null_matched']))
    dump('FRESH_INPUTS',dict(sealed_utc=utc(),rows=rows,answers_sealed_before_any_solver=True,roundtrips=roundtrips,answers_remain_sealed=True))
    dump('STAGE0',dict(status='PASS',ab=pin(R/'STAGE0_AB.json'),fresh=pin(R/'FRESH_INPUTS.json'),awake_seconds=clock('stage0_after')))
    checkpoint('Stage 0 PASS and fresh answer seals',extra=['scripts/cs1356_fresh.py'])
if __name__=='__main__':globals()[sys.argv[1]]()
