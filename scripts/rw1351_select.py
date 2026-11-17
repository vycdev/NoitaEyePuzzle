"""Fresh public works, source exclusions and sealed synthetic practice plants."""
from rw1351_common import *
import html, urllib.request
LANE1=Path('/Users/vycdev/code/NoitaEyePuzzle')
SOURCE_FILES=[
 'results/tcladder_1283_20261110/SOURCES.json',
 'results/tcladder_1283_20261110/RESERVATIONS.json',
 'results/tcladder_1283_20261110/v2/SOURCES.json',
 'results/tctime_1298_20261111/SOURCES.json',
 'results/tctime_1298_20261111/LONGJOB_RESERVATIONS.json',
 'results/midrung_1338_20261116/DEVELOPMENT_SOURCES.json',
 'results/learnstart_1339_20261116/SOURCES.json',
 'results/learnstart_1339_20261116/CONCURRENT_SOURCE_CHECK.json']
def book_rows(obj):
    if isinstance(obj,dict):
        if 'id' in obj and 'title' in obj:yield obj
        for k,v in obj.items():
            if k not in ('attempts','audit_bulk','source_audit'):yield from book_rows(v)
    elif isinstance(obj,list):
        for v in obj:yield from book_rows(v)
def exclusion_snapshot():
    metadata=[];rows=[]
    for rel in SOURCE_FILES:
        path=ROOT/rel;metadata.append(pin(path));rows+=list(book_rows(read(path)))
    foreign=LANE1/'results/lnsrepair_1350_20261117'
    names=sorted(p for p in foreign.iterdir() if p.suffix=='.json' and any(x in p.name for x in ('SOURCE','RESERV','FRESH','FREEZE','INPUT_SCOPE')))
    lane=[]
    for p in names:
        raw=p.read_bytes();lane.append(dict(path=str(p),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()));rows+=list(book_rows(json.loads(raw)))
    for base in (ROOT,LANE1,Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')):
        folder=base/'results/rung716_1346_20261117'
        if not folder.exists():continue
        for p in sorted(folder.iterdir()):
            if p.suffix=='.json' and any(v in p.name for v in ('SOURCE','RESERV','FRESH','FREEZE')):
                raw=p.read_bytes();lane.append(dict(path=str(p),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()));rows+=list(book_rows(json.loads(raw)))
    normalized=[];seen=set()
    for b in rows:
        if 'body' not in b or not isinstance(b['body'],dict) or 'sha256' not in b['body']:continue
        expected=b['body'];digest=expected['sha256']
        if digest in seen:continue
        seen.add(digest);p=Path(expected['path'])
        if p.is_absolute():
            try:rel=p.relative_to(ROOT)
            except ValueError:rel=Path(*p.parts[p.parts.index('generated'):])
        else:rel=p
        choices=[base/rel for base in (ROOT,LANE1,Path('/Users/vycdev/code/NoitaEyePuzzle-lane3'))]
        found=next((v for v in choices if v.exists() and hashlib.sha256(v.read_bytes()).hexdigest()==digest),None)
        assert found is not None,('EXCLUDED_PUBLIC_BODY_MISSING',b['id'],str(rel))
        h=hashlib.sha256(normalize(found.read_text()).encode()).hexdigest()
        normalized.append(dict(id=b['id'],original_body_sha256=digest,normalized_body_sha256=h,checked_public_path=str(found)))
    return dict(utc=utc(),metadata=metadata,lane1_metadata=lane,books=rows,normalized_bodies=normalized,
        inherited_lineages={'1309/1316/1322/1343/1344/1345':'Reuse1298/1283 plant sources; checked named controller source paths', '1326':'1298 LONGJOB_RESERVATIONS', '1338/1346':'1298 practice/reservations;1346 has no separate fresh sources at snapshot'},
        scope='IDs, normalized whole titles, visible provider aliases, normalized-body hashes. Extra exclusions1336/1339 source checks retained. No author independence claim.')
def choose():
    priority();clock('stage1_selection_before',True)
    assert read(R/'STAGE0.json')['status']=='PASS'
    # These public works are selected without generating or solving any plant.
    candidates=[('EN_a','en',3688),('EN_b','en',1870),('FI_a','fi',13564),('FI_b','fi',15023)]
    books=[]
    for tag,lang,bid in candidates:
        clock('download_'+tag,True)
        base='https://gutenberg.pglaf.org/'+'/'.join(str(bid)[:-1])+'/'+str(bid)+'/'
        attempts=[]
        for filename in (f'{bid}-0.txt',f'{bid}-8.txt',f'{bid}.txt'):
            url=base+filename
            try:
                raw=urllib.request.urlopen(url,timeout=20).read();break
            except Exception as e:attempts.append(dict(url=url,error=str(e)))
        else:raise RuntimeError(('PUBLIC_MIRROR_FETCH_FAILED',attempts))
        try:text=raw.decode('utf-8-sig')
        except UnicodeDecodeError:text=raw.decode('iso-8859-1')
        lo=re.search(r'\*\*\*\s*START OF .*?\*\*\*',text);hi=re.search(r'\*\*\*\s*END OF .*?\*\*\*',text);assert lo and hi
        body=normalize(text[lo.end():hi.start()]);assert len(body)>10000
        meta=text[:lo.start()]
        canonical={3688:'The Chronicles of Clovis',1870:'Reginald in Russia, and Other Sketches',13564:'Ensimmäiset novellit',15023:'Tunnustus: Tosikuvaus elämästä'}[bid]
        match=re.search(r'^Title:\s*(.+)',meta,re.M)
        title=match.group(1).strip() if match else canonical
        lm=re.search(r'^Language:\s*(.+)',meta,re.M)
        if lm:assert lm.group(1).strip()=={'en':'English','fi':'Finnish'}[lang]
        else:
            counts=collections.Counter(body.split());assert lang=='fi' and counts['ja']>=10 and counts['ja']>3*counts['och']
        rawpath=G/f'books/PG{bid}.txt';rawpath.write_bytes(raw)
        bodypath=G/f'books/{tag}.txt';bodypath.write_text(body)
        mp=G/f'books/PG{bid}_metadata.txt';mp.write_text(meta)
        books.append(dict(tag=tag,language=lang,id=f'PG:{bid}',title=title,title_aliases=sorted({title,canonical}),PG_aliases=[bid],url=url,body=pin(bodypath),raw=pin(rawpath),metadata=pin(mp),fetch_attempts=attempts,provider='Public Project Gutenberg mirror pglaf; canonical www endpoint returned503'))
    # Refresh both origin and lane1 immediately before reserving the selection.
    timed(['git','fetch','origin'],'source_fetch',timeout=60)
    excluded=exclusion_snapshot()
    for i,b in enumerate(books):
        for old in excluded['books']+books[:i]:
            assert b['id']!=old['id'],('USED_ID',b['id'])
            assert normalize(b['title'])!=normalize(old['title']),('USED_TITLE',b['id'])
            assert not {normalize(v) for v in b['title_aliases']} & {normalize(v) for v in old.get('title_aliases',[old['title']])},('USED_TITLE_ALIAS',b['id'])
            assert not set(b['PG_aliases'])&set(old.get('PG_aliases',[])),('USED_ALIAS',b['id'])
            if 'body' in old:assert b['body']['sha256']!=old['body']['sha256'],('USED_BODY',b['id'])
        assert b['body']['sha256'] not in {v['normalized_body_sha256'] for v in excluded['normalized_bodies']},('USED_NORMALIZED_BODY',b['id'])
    write(G/'books/SOURCES.json',dict(books=books,exclusions=excluded))
    dump('SELECTION',dict(selected_utc=utc(),freeze_sha256=pin(ROOT/'results/rowpool_1348_20261117/FREEZE.json')['sha256'],works=[dict(tag=b['tag'],id=b['id'],body_sha256=b['body']['sha256'],raw_sha256=b['raw']['sha256'],metadata_sha256=b['metadata']['sha256']) for b in books]))
    checkpoint('reserve four fresh works by IDs and hashes before generation')
    clock('stage1_selection_after')
def generate():
    priority();clock('stage1_generation_before',True)
    assert (R/'SELECTION.json').exists()
    sources=read(G/'books/SOURCES.json');dump('SOURCES',sources)
    rows=[];trips=[]
    for i,tag in enumerate(TAGS):
        b=next(v for v in sources['books'] if v['tag']==tag)
        assert pin(ROOT/b['body']['path'])==b['body']
        textseed=FREEZE['fresh_seed_namespace']['text'][i];keyseed=FREEZE['fresh_seed_namespace']['key'][i]
        pt,draws=source((ROOT/b['body']['path']).read_text(),textseed)
        key,tries=keygen(keyseed,29);ct=encrypt(pt,key,29)
        p=dict(n=29,a=27,readers=FREEZE['framing']['readers'],language=b['language'],ciphertext=ct,crib=[[x if t<k else None for t,x in enumerate(row)] for row,k in zip(pt,FREEZE['framing']['known_prefixes'])])
        a=dict(key=key,plaintext=pt,text_seed=textseed,key_seed=keyseed,book=b['id'],draw_offsets=draws,rejection_attempts=tries,law='L1249')
        assert legal(key,29) and decrypt(ct,key,29)==pt and physical(pt,key,29)==ct
        assert certificate(p,key,pt) and sum(x is not None for row in p['crib'] for x in row)==385
        assert all(x!=y for row in ct for x,y in zip(row,row[1:]))
        ip=G/f'inputs/{tag}.json';ap=G/f'answers/{tag}.json';write(ip,p);write(ap,a)
        rows.append(dict(tag=tag,input=pin(ip),answer=pin(ap),text_seed=textseed,key_seed=keyseed))
        trips.append(dict(tag=tag,messages=9,characters=1027,legal=True,pull_encrypt_push_decode_and_independent_physical='PASS'))
    null=read(G/'inputs/EN_a.json');rng=random.Random(FREEZE['fresh_seed_namespace']['null_shuffle'])
    for ct,crib in zip(null['ciphertext'],null['crib']):
        k=next((i for i,x in enumerate(crib) if x is None),len(crib));suffix=ct[k:];rng.shuffle(suffix);ct[k:]=suffix
    write(G/'inputs/null.json',null)
    dump('SEALED_INPUTS',dict(sealed_utc=utc(),plants=rows,null=dict(input=pin(G/'inputs/null.json'),shuffle_seed=FREEZE['fresh_seed_namespace']['null_shuffle'],base='EN_a'),answers_sealed_before_any_solver=True,answer_separation='Evaluator-only answer directory; solver functions receive packets and pools only. Procedural separation, no OS-isolation claim.'))
    dump('ROUNDTRIPS',dict(status='PASS',rows=trips))
    old=read(R/'STAGE0.json');old['fresh_roundtrips']='PASS';dump('STAGE0',old)
    dump('PROTOCOL',dict(freeze=pin(ROOT/'results/rowpool_1348_20261117/FREEZE.json'),settings=FREEZE,rounds=[['EN_a','FI_a'],['EN_b','FI_b']],index_mapping=TAGS,futility='0/2 round1: stop; 3/4 impossible',round2_minimum_remaining=6500,null_minimum_remaining=6500,null_pool_size=6,maximum_workers=2,numerical_threads=1,owner_gate_credit=0,Eye_input_access=False))
    clock('stage1_generation_after');checkpoint('all four answers and matched null sealed; fresh round trips pass')
if __name__=='__main__':globals()[sys.argv[1]]()
