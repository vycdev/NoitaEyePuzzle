"""Committed reservation union, public-book validation and metadata-only pins."""
from cf1232_common import *
import html, unicodedata, urllib.request
def norm(x):
    return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(x).lower().replace('w','v')).encode('ascii','ignore').decode()).strip()
def git_blobs(rev,paths):
    raw=subprocess.check_output(['git','cat-file','--batch'],input=''.join(rev+':'+p+'\n' for p in paths).encode())
    pos=0
    for p in paths:
        end=raw.index(b'\n',pos);header=raw[pos:end].split();n=int(header[-1]);pos=end+1
        yield p,raw[pos:pos+n];pos+=n+1
def audit():
    rev=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    paths=[p for p in subprocess.check_output(['git','ls-tree','-r','--name-only',rev],text=True).splitlines() if re.search(r'(?:^|_)RESERVATIONS?(?:[_0-9.]|$)',Path(p).name) and Path(p).suffix=='.json']
    nums=set();strings=set();titles=set();intervals=[];metadata=[]
    def walk(x,k=''):
        if isinstance(x,dict):
            for a,b in x.items():walk(b,a)
        elif isinstance(x,list):
            if len(x)==2 and all(type(a)==int for a in x) and min(x)>100000 and x[0]<=x[1]:intervals.append(x)
            for a in x:walk(a,k)
        elif type(x)==int and 0<x<100000:nums.add(x)
        elif isinstance(x,str):
            strings.add(x)
            if 'title' in k.lower():titles.add(norm(x))
            for z in re.findall(r'(?:/ebooks/|/epub/|PG)(\d+)',x):nums.add(int(z))
    for p,raw in git_blobs(rev,paths):
        walk(json.loads(raw));metadata.append(dict(path=p,bytes=len(raw),sha256=sha(raw)))
    x=dict(revision=rev,metadata=metadata,numeric_union=sorted(nums),strings=sorted(strings),titles=sorted(titles),seed_intervals=intervals)
    write(G/'reservation_audit.json',x);return x
def fetch(url,p):
    if not p.exists():p.write_bytes(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NoitaPuzzleResearch1232 public text'}),timeout=25).read())
    return p.read_bytes().decode('utf-8-sig')
def main():
    setup();clock('stage0');disk('stage0');status=job_status('stage0')
    au=audit();nums=set(au['numeric_union']);strings=set(au['strings']);titles=set(au['titles'])
    seeds={k:[6123200000+i*100000,6123299999+i*100000] for i,k in enumerate(['root','controls','pilot','gate','null','tail'])}
    assert all(b<c or d<a for a,b in seeds.values() for c,d in au['seed_intervals'])
    pool=read(ROOT/'results/tknear_1229_20261109/SOURCE_POOL1229.json');books=[];attempts=[]
    for b in pool['candidates']:
        if b['book'] in strings or norm(b['title']) in titles or b['body']['bytes']<20000:continue
        old=ROOT/b['body']['path']
        if not old.exists():old=Path('/Users/vycdev/code/NoitaEyePuzzle')/b['body']['path']
        if old.exists():
            raw=old.read_bytes();assert len(raw)==b['body']['bytes'] and sha(raw)==b['body']['sha256']
            bp=G/f'books/FI{len(books)}.body.txt';bp.write_bytes(raw)
            books.append(dict(b,body=pin(bp),donor=str(old),role='fresh_FI',prior_pool='SOURCE_POOL1229',reserved_ID_check=True))
        if len(books)==2:break
    assert len(books)==2,'NEED_TWO_FRESH_FINNISH_WORKS'
    for bid in (n for n in range(75450,75800) if n not in nums):
        assert clock('source_validation')<1400,'STAGE0_CAP'
        try:
            rp=G/f'books/PG{bid}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';s=fetch(url,rp)
            a=re.search(r'\*\*\* START OF .*?\*\*\*',s);z=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert a and z
            head=s[:a.start()];assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English'
            title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip();assert norm(title) not in titles
            body=s[a.end():z.start()];counts=collections.Counter(re.findall('[a-z]+',body.lower()))
            assert len(body)>30000 and counts['the']>30 and counts['and']>30
            bp=G/f'books/PG{bid}.body.txt';bp.write_text(body)
            books.append(dict(book=bid,language='EN',title=title,url=url,raw=pin(rp),body=pin(bp),role='fresh_EN',reserved_ID_check=True))
            print('SOURCE',bid,title,flush=True)
            if len(books)==4:break
        except Exception as e:attempts.append(dict(book=bid,error=repr(e)))
    assert len(books)==4
    assert all(b['book'] not in (nums if type(b['book'])==int else strings) and norm(b['title']) not in titles for b in books)
    dump('SOURCES1232',dict(utc=utc(),books=books,attempts=attempts,normalization='A27 NFKD ascii lowercase and space; original OCR retained before normalization',no_plants=True))
    dump('RESERVATIONS1232',dict(utc=utc(),selected=books,seeds=seeds,audit=pin(G/'reservation_audit.json'),reservation_files=len(au['metadata']),metadata=au['metadata'],numeric_count=len(nums),string_count=len(strings),all_committed_RESERVATIONS=True,includes_1230_1231_metadata=True,no_plants=True))
    meta=read(ROOT/'results/relabeljoin_1224_20261109/PINS1224.json')
    pp=['results/coreskel3_1225_20261109/SKELETON1225.json','scripts/m74g_1014_v3.py','results/small_key_longjob_20261102/READABILITY_V3.md','scripts/m110_1228_models.py','scripts/m110_1228_root.py','scripts/m110_1228_root_native.cpp']
    pins=[pin(ROOT/p) for p in pp]
    raw=subprocess.check_output(['git','show','02816852c:'+pp[0]]);assert raw==(ROOT/pp[0]).read_bytes()
    dump('PINS1232',dict(utc=utc(),start=START.isoformat(),deadline=DEADLINE.isoformat(),tail_cutoff=TAIL_END.isoformat(),S3_commit='02816852c',pins=pins,Eye_metadata_only=meta['Eye_metadata_only'],parents_metadata_only=meta['parents_metadata_only'],Eye_parent_bytes_read=0,decoder_gate_pins='added by INVENTORY1232; no root target before ROOTFREEZE1232',worker_limit=1 if ' running,' in status else 2,owned_paths=['scripts/cf1232_*','results/copyfree_1232_20261109','generated/cf1232','notes/COPYFREE_20261109.md','notes/pending/step1232_IDEAS_ROWS.md']))
    (ROOT/'notes/COPYFREE_20261109.md').write_text('# COPYFREE — step 1232, lane 3\n\nNo readable Eye text has appeared. Start: '+START.isoformat()+'. Deadline: '+DEADLINE.isoformat()+'. All UTC elapsed is charged as awake time on the owner-declared nonsleeping Mac. One numerical worker while cribmenu_job_1220 runs; task-local bulk ceiling 2 GiB; launch/stop disk floors 6/3 GiB.\n\nStage 0 reserves four unused public works and disjoint source/key seeds before any plant. PINS1232 binds S3 at 02816852c, A27 v3 and metadata for the sealed framed Eye and eight direct 1222/1224 parents. No Eye or parent payload has been opened.\n')
    dump('STAGE0_1232',dict(utc=utc(),charged_seconds=clock('stage0_done'),free_bytes=disk('stage0_done'),job_status=status,books=4,Eye_parent_bytes_read=0,deletion_count=0))
    checkpoint('stage0 reservations and metadata-only pins before plants')
if __name__=='__main__':main()
