"""Pins and exact administrative reservation history; fresh public books."""
from m98_1158_common import *
import urllib.request, unicodedata
def main():
    clock('stage0_start');head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    paths=['AGENTS.md','notes/IDEAS.md','data/research-map.json']
    paths += ['notes/MARATHON'+str(i)+'_20261106.md' for i in range(90,98)]
    paths += ['notes/'+x for x in ['FAMDIV_20261106.md','FAMDIV2_20261106.md','FAMDIV3_20261106.md','FAMDIV3B_20261106.md','SRCDEC_20261106.md','TCDEC_20261106.md','ROTDEC_20261107.md']]
    paths += ['scripts/'+s for s in ['m96_1141_countgate.py','sd1151_sourcesat.py','sd1151_models.py','sd1151_common.py','sd1151_metrics.cpp','cy1135_measure.py','rt1065_native.cpp','m86_1084_nulls.py','rt1065_screen.py','fs1076_readability.py','m74g_1014_v3.py','tc1154_conditioning.py','m97_1149_models.py']]
    pins=[]
    for s in paths:
        p=ROOT/s;dst=G/'pinned'/s;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(p.read_bytes());pins.append(pin(p))
    ids=set();hashes=set();inventory=[];objects={};clones=[]
    def walk(x,key=''):
        if isinstance(x,dict):
            for k,v in x.items():walk(v,k.lower())
        elif isinstance(x,list):
            if any(s in key for s in ('book','used_ids','reserved_ids','source_ids','candidate_ids','retired_used')):ids.update(int(v) for v in x if str(v).isdigit())
            for v in x:walk(v,key)
        elif isinstance(x,int) and key in ('book','bid','book_id','gutenberg_id','pg_id','ebook_id'):ids.add(x)
        elif isinstance(x,str):
            ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|A27_|A30_)(\d{2,6})',x)));hashes.update(re.findall(r'\b[a-f0-9]{64}\b',x))
    for lane in range(1,16):
        root=ROOT.with_name('NoitaEyePuzzle'+('' if lane==1 else '-lane'+str(lane)))
        if not (root/'.git').exists():continue
        h=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip();clones.append(dict(lane=lane,head=h))
        exact=subprocess.check_output(['git','ls-files','--','results/*/RESERV*.json','results/*/SOURCES*.json','results/*/FRESHNESS*.json'],cwd=root,text=True).splitlines()
        exact=[p for p in exact if p!=str((R/'RESERVATIONS1158.json').relative_to(ROOT)) and p!=str((R/'SOURCES1158.json').relative_to(ROOT))]
        out=subprocess.check_output(['git','rev-list','--objects','--all','--',*exact],cwd=root,text=True)
        safe=[]
        for line in out.splitlines():
            if ' ' not in line:continue
            sha,path=line.split(' ',1)
            if len(Path(path).parts)!=3 or any(v in path.lower() for v in ('longjob','long_job','long-job','queue','answer','truth','input','eye_','/generated/')):continue
            if not re.match(r'results/[^/]+/(?:RESERV|SOURCES|FRESHNESS)',path):continue
            if sha not in objects:safe.append((sha,path));objects[sha]=path
        if safe:
            proc=subprocess.run(['git','cat-file','--batch'],input=''.join(s+'\n' for s,_ in safe).encode(),stdout=subprocess.PIPE,cwd=root,check=True)
            data=proc.stdout;pos=0
            for sha,path in safe:
                end=data.index(b'\n',pos);hdr=data[pos:end].decode().split();size=int(hdr[2]);raw=data[end+1:end+1+size];pos=end+size+2
                if hdr[1]!='blob':continue
                try:walk(json.loads(raw))
                except (ValueError,TypeError):continue
                inventory.append(dict(lane=lane,path=path,git_blob=sha,sha256=hashlib.sha256(raw).hexdigest()))
    reserved=[i for i in range(81000,90000) if i not in ids][:80]
    # Recent English prose candidates are used only after exact metadata disjointness.
    reserved += [i for i in range(76000,81000) if i not in ids][:80]
    write(G/'reservation_inventory.json',dict(records=inventory,prior_hashes=sorted(hashes),prior_ids=sorted(ids)))
    res=dict(start_utc=START.isoformat(),origin_pin=head,clones=clones,committed_safe_blobs=len(inventory),prior_ids=sorted(ids),reserved_ids=reserved,used_ids=[],inventory=pin(G/'reservation_inventory.json'),qualification='All reachable committed safe reservation/source/freshness metadata in accessible clones; protected/uncommitted metadata is not inspected and cannot confer freshness assurance.',seeds=dict(pilot=[1158100000,1158100001],pilot_null=[1158150000,1158150001],gate=list(range(1158400000,1158400004)),gate_null=list(range(1158450000,1158450004)),eye_null=list(range(1158300000,1158300004))))
    write(R/'RESERVATIONS1158.json',res)
    # PG current catalogue does not yet reach81000; choose available disjoint candidates below.
    candidates=[i for i in range(76000,81000) if i not in ids]
    attempts=[];books=[]
    for bid in candidates:
        if len(books)==8:break
        try:
            url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8';raw=urllib.request.urlopen(url,timeout=12).read();s=raw.decode('utf-8-sig')
            title=re.search(r'^Title:\s*(.+)$',s,re.M);lang=re.search(r'^Language:\s*(.+)$',s,re.M)
            title=title.group(1).strip() if title else '?';lang=lang.group(1).strip() if lang else '?'
            if lang!='English' or any(w in title.lower() for w in ('poems','verse','dictionary','index','catalog','drama')):attempts.append(dict(book=bid,status='SOURCE_ONLY_SKIP',title=title,language=lang));continue
            a=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I);assert a and z
            body=unicodedata.normalize('NFKD',s[a.end():z.start()].lower()).encode('ascii','ignore').decode();body=re.sub('[^a-z]+',' ',body).strip()
            if len(body)<20000:attempts.append(dict(book=bid,status='SOURCE_ONLY_SHORT'));continue
            assert hashlib.sha256(raw).hexdigest() not in hashes and hashlib.sha256(body.encode()).hexdigest() not in hashes
            rp=G/f'books/PG{bid}.raw.txt';np=G/f'books/PG{bid}.txt';rp.write_bytes(raw);np.write_text(body)
            row=dict(book=bid,title=title,language=lang,url=url,raw=pin(rp),normalized=pin(np));books.append(row);attempts.append(dict(book=bid,status='USED',title=title));print('BOOK',bid,title,flush=True)
        except Exception as e:attempts.append(dict(book=bid,status='FETCH_ERROR',error=str(e)))
        if time.monotonic() and (dt.datetime.now(dt.timezone.utc)-START).total_seconds()>1050:break
    assert len(books)>=2,'External source availability blocker'
    res['reserved_ids']=sorted(set(res['reserved_ids']+[r['book'] for r in books]));res['used_ids']=[r['book'] for r in books]
    res['roles']={k:res['used_ids'][s:e] for k,s,e in [('train',0,2),('pilot',2,4),('gate',4,8)]}
    write(R/'RESERVATIONS1158.json',res);write(R/'SOURCES1158.json',dict(books=books,attempts=attempts,all_raw_normalized_hashes_and_ids_disjoint=True))
    write(R/'PINS1158.json',dict(start_utc=START.isoformat(),deadline_utc=DEADLINE.isoformat(),commit=head,files=pins,packet_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',memory_cap_per_solver=6*1024**3,worker_cap=2,Eye_imports=0,owned=['scripts/m98_1158_*','generated/m98_1158/','results/marathon98_1158_20261107/','notes/MARATHON98_20261107.md','notes/pending/step1158_IDEAS_ROWS.md']))
    digest='''# MARATHON98 — step1158, lane2

Start2026-11-07T01:16:50Z; deadline04:46:50Z. All elapsed time is charged awake. At most two numerical workers, each one thread; every solver child receives6GiB RLIMIT_AS and RLIMIT_DATA and a foreground real-time watchdog. Stages0–3are synthetic only. Owner98%plus proven equivalence gate is unchanged.

## One-page prior kill digest

-1145: fixed small printed alphabets cannot reach83; raw quinary digit transposition lacks enough zero digits. Free83!naming revives the latter, so do not transfer the raw exclusion. Pads and arbitrary packet permutations lack identifiability.
-1148: Hill/fractionation keys need exact block image/reach counts; support and copied-span claims cannot use an average reach or arbitrary universal transport assumption.
-1150: all-period literal quinary Trifid is narrowly excluded; compression-first ports require their own exact framing and consumer, not a renamed digit adapter.
-1153: six printed bits give at most64labels for every key. Compression legality and a rotor's S3toy certificate do not supply full83recovery power. Rotor83slices are reserved to lane3here.
-1149: greedy exhaustion stopped15designs but is not a design exclusion; difference ranks have only53residues, a valid whole-support death.
-1151: SOURCESAT1151 distinguishes WITNESS, finite-grammar EXACT_UNSAT and CAP. CT_LAST can have zero held-key source mass; never redraw an incompatible planted key. All six Eye deaths lay inside random death bands.
-1154:918distinct opening-trie cells replace1027independent observations under the declared conditional law. Price12/24letter shared-opening cribs separately. TC/K0slices are reserved to lane1.
-1155: supplied-component rotor recovery does not establish unknown-plaintext power; capped exact legality excludes no key. Preserve first-plant WALL and distinguish unrun from0/64.

Stage0pins the named reports, unchanged COUNTGATE1141, SOURCESAT1151,1084strict nulls,1085transport precedents and A27v3definitions. Fresh-book metadata is audited over safe committed history in accessible clones; missing or protected reservations remain an explicit freshness limit. No Eye data is opened or hashed here.
'''
    (ROOT/'notes/MARATHON98_20261107.md').write_text(digest)
    clock('stage0_complete',books=res['used_ids'],safe_metadata_blobs=len(inventory));checkpoint('stage0 pins reservations fresh books and kill digest')
if __name__=='__main__':main()
