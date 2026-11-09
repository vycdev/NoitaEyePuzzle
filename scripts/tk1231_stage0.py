"""Fresh public puzzle sources and committed reservations; no Eye bytes."""
from tk1231_common import *
import html, unicodedata, urllib.request
from urllib.parse import unquote
def norm(s):
    return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(s).lower().replace('w','v')).encode('ascii','ignore').decode()).strip()
def reservations():
    rev=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    paths=[p for p in subprocess.check_output(['git','ls-tree','-r','--name-only',rev],text=True).splitlines() if 'RESERVATION' in Path(p).name and Path(p).suffix=='.json' and not p.startswith(str(R.relative_to(ROOT))) ]
    nums=set();strings=set();titles=set();intervals=[];metadata=[]
    def visit(x,k=''):
        if isinstance(x,dict):
            for a,b in x.items():visit(b,a)
        elif isinstance(x,list):
            if len(x)==2 and all(type(v)==int for v in x) and min(x)>100000:intervals.append(x)
            for a in x:visit(a,k)
        elif type(x)==int and 0<x<100000:nums.add(x)
        elif isinstance(x,str):
            strings.add(x);strings.add(unquote(x))
            if 'title' in k.lower():titles.add(norm(x))
            for z in re.findall(r'(?:/ebooks/|/epub/|PG)(\d+)',x):nums.add(int(z))
    for p in paths:
        raw=subprocess.check_output(['git','show',rev+':'+p]);visit(json.loads(raw));metadata.append(dict(path=p,bytes=len(raw),sha256=sha(raw)))
    return dict(revision=rev,metadata=metadata,numeric_union=sorted(nums),strings=sorted(strings),titles=sorted(titles),seed_intervals=intervals)
def fetch(url,p):
    clock('source:'+p.name,True)
    if not p.exists():p.write_bytes(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 Noita public puzzle research'}),timeout=25).read())
    return p.read_text(encoding='utf-8-sig')
def main():
    clock('stage0',True);a=reservations();write(G/'reservation_audit.json',a);nums=set(a['numeric_union']);strings=set(a['strings']);titles=set(a['titles']);books=[];attempts=[]
    # Reuse qualified public pool candidates, not their earlier plant source texts.
    for b in read(ROOT/'results/tknear_1229_20261109/SOURCE_POOL1229.json')['candidates']:
        if b['book'] in strings or b['url'] in strings or norm(b['title']) in titles:continue
        text=(ROOT/b['body']['path']).read_text();raw=(ROOT/b['raw']['path']).read_bytes()
        assert sha(raw)==b['raw']['sha256'] and sha(text.encode())==b['body']['sha256']
        tok=collections.Counter(re.findall('[a-zåäö]+',text.lower()));counts={k:tok[k] for k in ['ja','että','och','att']}
        assert counts['ja']>4*(counts['och']+1) and counts['että']>0 and len(text)>2000
        i=len(books);bp=G/f'books/FI{i}.body.txt';rp=G/f'books/FI{i}.html';bp.write_text(text);rp.write_bytes(raw)
        books.append(b|dict(body=pin(bp),raw=pin(rp),language_counts=counts))
        if len(books)==2:break
    assert len(books)==2
    for bid in range(75100,75800):
        if bid in nums:continue
        try:
            rp=G/f'books/PG{bid}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';s=fetch(url,rp)
            x=re.search(r'\*\*\* START OF .*?\*\*\*',s);z=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert x and z
            h=s[:x.start()];assert re.search(r'^Language:\s*(.+)',h,re.M)[1].strip()=='English'
            title=re.search(r'^Title:\s*(.+)',h,re.M)[1].strip();assert norm(title) not in titles
            bp=G/f'books/PG{bid}.body.txt';bp.write_text(s[x.end():z.start()]);assert bp.stat().st_size>20000
            books.append(dict(book=bid,title=title,url=url,language='EN',body=pin(bp),raw=pin(rp),unreserved=True));print('EN',bid,title,flush=True)
            if len(books)==4:break
        except Exception as e:attempts.append(dict(book=bid,error=repr(e)))
    assert len(books)==4
    seeds={k:[4231000000+i*100000,4231000000+(i+1)*100000-1] for i,k in enumerate(['pilot','full','null','AB','gate','copyfree','drop','dihedral','proposal'])}
    a2=reservations();assert all(b['book'] not in (set(a2['numeric_union']) if type(b['book'])==int else set(a2['strings'])) and norm(b['title']) not in set(a2['titles']) for b in books)
    assert all(b<x or y<a for a,b in seeds.values() for x,y in a2['seed_intervals'])
    write(G/'reservation_recheck.json',a2)
    dump('SOURCES1231',dict(books=books,attempts=attempts))
    dump('RESERVATIONS1231',dict(utc=utc(),selected=books,seeds=seeds,audit=pin(G/'reservation_recheck.json'),metadata=a2['metadata'],no_plants=True,qualified_FI=True,scope='Every committed JSON reservation file; unused SOURCE_POOL1229 entries are checked by ID/title/URL/cross-reference and Finnish versus Swedish counts.'))
    old=read(ROOT/'results/tknear_1229_20261109/PINS1229.json');pins=[]
    for c,ps in [('508dba19f',['scripts/tk1229_closure.py','scripts/tk1229_model.py','scripts/tk1229_oracle.py','results/tknear_1229_20261109/PILOT_FREEZE1229.json']),('02816852c',['results/coreskel3_1225_20261109/SKELETON1225.json']),('dbb58bf22',['scripts/rj1224_law.py','scripts/rj1224_joint.cpp','scripts/rj1224_baseline.cpp','scripts/rj1224_solver.py'])]:
        for p in ps:
            raw=subprocess.check_output(['git','show',c+':'+p]);assert raw==(ROOT/p).read_bytes();pins.append(dict(commit=c,path=p,sha256=sha(raw),bytes=len(raw)))
    for p in old['A27_v3']:assert pin(ROOT/p['path'])==p
    dump('PINS1231',dict(utc=utc(),start=START.isoformat(),deadline=DEADLINE.isoformat(),pins=pins,A27_v3=old['A27_v3'],Eye_metadata_only=old['Eye_metadata_only'],parents_metadata_only=old['parents_metadata_only'],Eye_parent_bytes_read=0))
    rev=a2['revision'];ledger=ROOT/'notes/IDEAS.md';s=ledger.read_text();fold=[]
    for p in subprocess.check_output(['git','ls-tree','-r','--name-only',rev,'notes/pending'],text=True).splitlines():
        if p.endswith('_IDEAS_ROWS.md'):
            raw=subprocess.check_output(['git','show',rev+':'+p]);s+='\n\n<!-- FOLDED1231 '+p+' '+sha(raw)+' -->\n'+raw.decode();(ROOT/p).unlink();fold.append(p)
    s+='\n\n| new2193 / 1231 map | 1 | Prior 1226 scope. | SWAP T1 gate PASS with capped Eye call; Saddle host-prefix proof and strict17/18 fact retain their stated scopes. No new transport-host run. |\n'
    ledger.write_text(s);dump('LEDGER_FOLD1231',dict(paths=fold))
    (ROOT/'notes/TKNEAR2_20261109.md').write_text('# TKNEAR2 — step 1231, lane 1\n\nStart 2026-11-09T16:10:22Z; deadline20:10:22Z. Every UTC second is charged as awake time. At most2single-thread numerical workers; new bulk<3GiB; launch6GiB/stop3GiB. Initial free20080000KiB, so no old generated file deletion is needed. No Eye/parent bytes read in Stage0.\n')
    subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
    dump('STAGE0_1231',dict(utc=utc(),seconds=clock('stage0_done'),free_bytes=shutil.disk_usage(ROOT).free,deleted=[],Eye_parent_bytes_read=0))
    checkpoint('stage0 fresh reservations and pins',True)
if __name__=='__main__':main()
