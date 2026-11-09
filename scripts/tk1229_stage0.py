"""Mechanical committed-book reservations, fresh public sources and pins."""
from tk1229_common import *
import html, unicodedata, urllib.request
def norm(s):
    return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(s).lower().replace('w','v')).encode('ascii','ignore').decode()).strip()
def fetch(url,path):
    clock('fetch:'+path.name,True)
    if not path.exists():
        data=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NoitaPuzzleResearch/1229 public corpus'}),timeout=30).read(); path.write_bytes(data)
    return path.read_bytes().decode('utf-8-sig')
def main():
    clock('stage0',True)
    rev=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    paths=[p for p in subprocess.check_output(['git','ls-tree','-r','--name-only',rev],text=True).splitlines() if 'RESERVATION' in Path(p).name and Path(p).suffix=='.json']
    nums=set(); strings=set(); titles=set(); intervals=[]; metadata=[]
    def visit(x,k=''):
        if isinstance(x,dict):
            for a,b in x.items():visit(b,a)
        elif isinstance(x,list):
            if len(x)==2 and all(type(v)==int for v in x) and min(x)>100000:intervals.append(x)
            for a in x:visit(a,k)
        elif type(x)==int and 0<x<100000:nums.add(x)
        elif isinstance(x,str):
            strings.add(x)
            if 'title' in k.lower():titles.add(norm(x))
            for z in re.findall(r'(?:RB:|runeberg\.org/)([^\s"?]+)',x):strings.add('RB:'+z.rstrip('/'))
            for z in re.findall(r'(?:/ebooks/|/epub/|PG)(\d+)',x):nums.add(int(z))
    for p in paths:
        raw=subprocess.check_output(['git','show',rev+':'+p]); visit(json.loads(raw)); metadata.append(dict(path=p,bytes=len(raw),sha256=sha(raw)))
    audit=dict(revision=rev,metadata=metadata,numeric_union=sorted(nums),strings=sorted(strings),titles=sorted(titles),seed_intervals=intervals)
    write(G/'reservation_audit.json',audit)
    seeds={k:[4122900000+i*100000,4122900000+(i+1)*100000-1] for i,k in enumerate(['pilot','full','null','oracle','AB','gate','tail'])}
    assert all(b<x or y<a for a,b in seeds.values() for x,y in intervals)
    books=[]; pool=[]; attempts=[]
    # Magazine volumes are distinct works, checked by normalized volume ID and title.
    candidates=['valvoja/'+str(y) for y in range(1888,1910)]+['kirjapaino/'+str(y) for y in range(1891,1908)]
    for bid in candidates:
        key='RB:'+bid
        if key in strings:continue
        assert clock('FI source pool')<1450,'STAGE0_CAP'
        try:
            stem=bid.replace('/','_'); parent=fetch('https://runeberg.org/'+bid.split('/')[0]+'/',G/f'books/{bid.split("/")[0]}.index.html')
            idx=fetch('https://runeberg.org/'+bid+'/',G/f'books/{stem}.index.html')
            assert 'lang="fi"' in parent or 'lang="fi"' in idx,'NO_FINNISH_METADATA'
            title=html.unescape(re.search('<title>(.*?)</title>',parent,re.S)[1]).strip()+' '+bid.split('/')[-1]
            assert norm(title) not in titles,'RESERVED_TITLE'
            url='https://runeberg.org/download.pl?mode=ocrtext&work='+bid
            rp=G/f'books/{stem}.raw.txt'; raw=fetch(url,rp); assert '<html' not in raw[:500].lower()
            text=html.unescape(re.sub('<[^>]+>',' ',raw)); tok=collections.Counter(re.findall('[a-zåäö]+',text.lower()))
            counts={k:tok[k] for k in ('ja','että','on','och','att','the','and')}
            assert len(text)>20000 and counts['ja']>=20 and counts['että']>=2 and counts['ja']>4*(counts['och']+1),'NOT_FINNISH_PROSE'
            bp=G/f'books/{stem}.body.txt';bp.write_text(text)
            assert key not in strings and norm(title) not in titles
            row=dict(book=key,language='FI',title=title,url=url,index_url='https://runeberg.org/'+bid+'/',raw=pin(rp),body=pin(bp),language_counts=counts,metadata_language='fi',unreserved=True)
            (books if len(books)<2 else pool).append(row); print('FI',key,counts,flush=True)
            if len(pool)==12:break
        except Exception as e:attempts.append(dict(book=key,error=repr(e)));print('reject',key,repr(e),flush=True)
    for bid in (x for x in range(75100,75500) if x not in nums):
        if len([b for b in books if b['language']=='EN'])==2:break
        assert clock('EN sources')<1450,'STAGE0_CAP'
        try:
            url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';rp=G/f'books/PG{bid}.raw.txt';s=fetch(url,rp)
            a=re.search(r'\*\*\* START OF .*?\*\*\*',s);z=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert a and z
            h=s[:a.start()];assert re.search(r'^Language:\s*(.+)',h,re.M)[1].strip()=='English'
            title=re.search(r'^Title:\s*(.+)',h,re.M)[1].strip();assert norm(title) not in titles
            bp=G/f'books/PG{bid}.body.txt';bp.write_text(s[a.end():z.start()]);assert bp.stat().st_size>20000
            books.append(dict(book=bid,language='EN',title=title,url=url,raw=pin(rp),body=pin(bp),unreserved=True)); print('EN',bid,title,flush=True)
        except Exception as e:attempts.append(dict(book=bid,error=repr(e)))
    assert len([b for b in books if b['language']=='EN'])==2
    assert all(b['book'] not in (nums if type(b['book'])==int else strings) for b in books+pool)
    dump('SOURCES1229',dict(books=books,attempts=attempts,no_plants=True))
    dump('RESERVATIONS1229',dict(utc=utc(),selected=books,seeds=seeds,audit=pin(G/'reservation_audit.json'),reservation_files=len(metadata),metadata=metadata,no_plants=True,qualified_FI=len([b for b in books if b['language']=='FI'])==2))
    dump('SOURCE_POOL1229',dict(utc=utc(),candidates=pool,requested=12,qualified=len(pool),not_reserved_for_use_by_1229=True,audit=pin(G/'reservation_audit.json')))
    pins=[]
    for commit,pp in [('02816852c',['results/coreskel3_1225_20261109/SKELETON1225.json']),('dbb58bf22',['scripts/rj1224_law.py','scripts/rj1224_joint.cpp','scripts/rj1224_solver.py']),('a7d00cb3c',['scripts/nc1227_engine.py','scripts/nc1227_plants.py','results/nearcopy_1227_20261109/PILOT_FREEZE1227.json'])]:
        for p in pp:
            raw=subprocess.check_output(['git','show',commit+':'+p]);assert raw==(ROOT/p).read_bytes();pins.append(dict(commit=commit,path=p,sha256=sha(raw),bytes=len(raw)))
    meta=read(ROOT/'results/relabeljoin_1224_20261109/PINS1224.json')
    dump('PINS1229',dict(utc=utc(),start=START.isoformat(),deadline=DEADLINE.isoformat(),pins=pins,Eye_metadata_only=meta['Eye_metadata_only'],parents_metadata_only=meta['parents_metadata_only'],A27_v3=[x for x in meta['pins'] if 'READABILITY' in x['path'] or 'm74g_1014_v3' in x['path']],Eye_parent_bytes_read=0))
    ledger=ROOT/'notes/IDEAS.md';s=ledger.read_text();fold=[]
    for p in subprocess.check_output(['git','ls-tree','-r','--name-only',rev,'notes/pending'],text=True).splitlines():
        if p.endswith('_IDEAS_ROWS.md'):
            raw=subprocess.check_output(['git','show',rev+':'+p]);s+='\n\n<!-- FOLDED1229 '+p+' '+sha(raw)+' -->\n'+raw.decode();(ROOT/p).unlink();fold.append(p)
    s+='\n\n| new2180 / 1229 scope | 1 | TC/K0 literal S3 copy closure. | The 1224 clause 10/11 contradiction applies to all 18 literal-copy assertions, at every finite deck size covered by the right-action law; changed-letter models require a new test. [Report](TKNEAR_20261109.md) |\n'
    ledger.write_text(s);dump('LEDGER_FOLD1229',dict(paths=fold))
    (ROOT/'notes/TKNEAR_20261109.md').write_text('# TKNEAR — step 1229, lane 1\n\nStart 2026-11-09 15:22:21 UTC; hard deadline 19:22:21 UTC. All UTC elapsed is charged as awake time. At most two single-thread workers. No Eye or parent bytes read during Stage 0. Source reservations and the further Finnish source pool are committed before plants.\n')
    subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
    dump('STAGE0_1229',dict(utc=utc(),seconds=clock('stage0_done'),books=len(books),FI_pool=len(pool),Eye_parent_bytes_read=0))
    checkpoint('stage0 source reservations, Finnish pool, pins and ledger',True)
if __name__=='__main__':main()
