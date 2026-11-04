"""Pin and build task-owned consumers; fresh public-book inventory only."""
from fpm991_common import *
from fpm991_models import CATALOG, write_table, encode
from fpm991_physical import encrypt
import urllib.request, unicodedata

def build():
    original = ROOT/'scripts/cll988_fallback_engine.cpp'
    target = ROOT/'scripts/fpm991_engine.cpp'
    target.write_bytes(original.read_bytes())
    subprocess.run(['clang++','-O3','-std=c++17',str(target),'-o',str(G/'engine')],check=True,capture_output=True)
    subprocess.run(['clang++','-O3','-std=c++17','-shared','-fPIC',str(ROOT/'scripts/lfn981_null_kernel.cpp'),str(ROOT/'scripts/lfn981_null_detect.cpp'),'-o',str(G/'null991.dylib')],check=True,capture_output=True)
    tables = [write_table(row['id'],G/'tables'/(row['id']+'.actions')) for row in CATALOG]
    write(R/'BUILD991.json',dict(adapter_source_byte_identical=sha(target)==sha(original),binary_sha256=sha(G/'engine'),tables=tables))

def metadata(x):
    ids=set(); hashes=set()
    def walk(z):
        if isinstance(z,dict):
            for k,v in z.items():
                if str(k).isdigit() and 100<int(k)<100000:ids.add(int(k))
                walk(v)
        elif isinstance(z,list):
            for v in z:walk(v)
        elif type(z)is int and 10<z<100000:ids.add(z)
        elif isinstance(z,str):
            hashes.update(re.findall(r'(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])',z))
            ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|(?:text|pg|A27_|A30_))(\d{3,6})',z)))
    walk(x); return ids,hashes

def inventory():
    subprocess.run(['git','fetch','origin','main'],check=True,capture_output=True)
    paths=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main','results'],text=True).splitlines()
    reg=read(ROOT/'results/fn_beam_977_20261103/SOURCE_FREEZE.json')
    selected={r['path'] for r in reg['registries'] if r['path'].startswith('results/') and '/generated/' not in r['path']}
    for p in paths:
        if 'jl964' in p or 'joint_long_964' in p:continue
        task=bool(re.search(r'_(?:95[89]|96\d|97\d|98\d|990)_2026110[34]/',p)) or p.startswith('results/marathon66_20261103/')
        if task and re.search(r'/[^/]*(?:SOURCE|BOOK|FRESHNESS|FREEZE)[^/]*\.json$',p):selected.add(p)
    ids=set();hashes=set();rows=[]
    for p in sorted(selected):
        if p not in paths or 'jl964' in p or 'joint_long_964' in p:continue
        raw=subprocess.check_output(['git','show','origin/main:'+p]);a,b=metadata(json.loads(raw));ids|=a;hashes|=b
        rows.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest(),ids=sorted(a),hashes=sorted(b)))
    return ids,hashes,rows

def freshness(close=False):
    clock('freshness_close_before' if close else 'freshness_before')
    ids,hashes,rows=inventory();write(G/('source_inventory_close.json' if close else 'source_inventory.json'),rows)
    if close:
        bad=[x['book'] for x in read(R/'FRESHNESS991.json')['chosen'] if x['book'] in ids or x['normalized_sha256'] in hashes or x['collapsed_sha256'] in hashes]
        write(R/'FRESHNESS_CLOSE991.json',dict(collision_books=bad,credited=not bad,source_lists=len(rows)))
        return
    chosen=[];rejected=[]
    for bid in range(41001,41200):
        if bid in ids:
            rejected.append(dict(book=bid,reason='Conservative committed source metadata union'));continue
        try:
            p=G/'books'/f'pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
            if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=25).read())
            raw=p.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);lang=re.search(r'^Language:\s*(.*)',raw,re.M)
            assert start and end and lang and lang[1].strip()=='English','language/header'
            body=unicodedata.normalize('NFC',raw[start.end():end.start()].lower());text=''.join(c for c in body if c in ABC)
            assert len(text)>30000,'short book'
            norm=hashlib.sha256(text.encode()).hexdigest();collapsed=hashlib.sha256(' '.join(re.sub('[^a-z]+',' ',body).split()).encode()).hexdigest()
            assert norm not in hashes and collapsed not in hashes,'hash collision'
            (G/'books'/f'A27_{bid}.txt').write_text(text)
            chosen.append(dict(book=bid,url=url,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1].strip(),raw_sha256=sha(p),normalized_sha256=norm,collapsed_sha256=collapsed,characters=len(text)))
        except Exception as e:rejected.append(dict(book=bid,reason=str(e)))
        if len(chosen)==8:break
    assert len(chosen)==8
    write(R/'FRESHNESS991.json',dict(chosen=chosen,ladder_books=chosen[:4],gate_books=chosen[4:],rejected=rejected,source_lists=len(rows),metadata_files=[dict(path=r['path'],sha256=r['sha256'])for r in rows],inventory_sha256=sha(G/'source_inventory.json'),rule='Conservative union of committed958-990 source/freeze metadata plus inherited977 registry; all reservations count. IDs and normalized/collapsed hashes fresh. Four ladder books, four disjoint gate books. Closeout collision removes credit without regrading.'))
    clock('freshness_checkpoint',books=len(chosen),source_lists=len(rows))

def controls():
    from fpm991_source import packet,provenance
    clock('stage1_before');out=[]
    for j,model in enumerate(['M61_A4','M61_A1','M62_K1','M63_G1']):
        spec=next(x for x in CATALOG if x['id']==model);rng=random.Random(991000000+j);ok=True;count=0;failure=None
        for i in range(1002):
            w=[rng.choice(d)for d in spec['domains']];q=list(range(83));rng.shuffle(q)
            if i<2:
                src=packet('A27',read(R/'FRESHNESS991.json')['ladder_books'][i]['book'],991001000+100*j+i);provenance(src);pt=src['plaintext']
            else:pt=[[rng.randrange(27)for _ in range(rng.randrange(1,121))]for b in range(rng.randrange(1,10))]
            expected=encode(model,w,q,pt);actual=encrypt(model,w,q,pt)
            if actual!=expected:ok=False;failure=dict(triple=i,expected=digest(expected),actual=digest(actual));break
            count+=sum(map(len,pt))
        row=dict(model=model,status='PASS'if ok else'FAILED_CONTROL',fresh_full_plants=min(i+1,2),random_triples=max(0,i-1),characters=count,failure=failure);out.append(row);print(canon(row),flush=True)
    write(R/'ADAPTER_CONTROLS991.json',dict(rows=out,independent_source='fpm991_physical.py; marathon original-chart card movement, no adapter imports',random_seed='991000000+j',plants_seed='991001000+100j+i',repair_rule='Any disagreement drops prior; no repair to match'))
    clock('stage1_checkpoint')

if __name__=='__main__':
    if '--close' in sys.argv:freshness(True)
    else:clock('stage0_checkpoint',pins=len(read(R/'PINS991.json')['files']));build();freshness();controls()
