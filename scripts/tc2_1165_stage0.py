"""SHA pins, exact reservation metadata, fresh public prose and own-child checks."""
from tc2_1165_common import *
from tc2_1165_limit import supervise
import urllib.request,unicodedata,importlib.util,shutil

def main():
    clock('stage0_before')
    pins=[pin(ROOT/'scripts'/p) for p in ['tc1154_models.py','tc1154_source.py','tc1154_native.cpp','tc1154_replay.py','tc1154_conditioning.py','tc1159_models.py','tc1159_source.py','tc1159_e1.cpp','tc1159_build.py','tc1159_replay.py','kc1152_models.py','kc1152_k0count.py','kc1152_count.py','af1162_limit.py','n1x995_source.py','n1x995_nulls.py']]
    rows=[]
    for mode,cap,limit in [('normal',10,1024*2**20),('memory',12,1024*2**20),('sleep',3,1024*2**20)]:
        for mon in ('libproc','libproc','self_report'):
            r=supervise(cap,str(ROOT/'scripts/tc2_1165_dummy.py'),[mode],limit,mon)
            rows.append(dict(mode=mode,**r))
            if r['reason']!='MONITOR_FAULT':break
        assert r['reason']=={'normal':None,'memory':'MEMORY','sleep':'TIME'}[mode],r
    write(R/'MONITOR_PREFLIGHT1165.json',dict(status='PASS',rows=rows,SIGALRM='disabled in libproc mode; only authorized self-report fallback uses timer',no_process_inventory=True))
    subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True)
    head=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()
    data=subprocess.check_output(['git','log','--raw','--no-abbrev','--format=%H',head,'--',':(glob)results/*/RESERVATION*.json'],text=True)
    blobs={};commit=None
    for line in data.splitlines():
        if re.fullmatch('[0-9a-f]{40}',line):commit=line;continue
        if not line.startswith(':'):continue
        fields=line.split('\t');path=fields[-1]
        if len(Path(path).parts)!=3 or not re.fullmatch(r'RESERVATIONS?\w*\.json',Path(path).name,re.I):continue
        if any(x in path.lower() for x in ('/generated/','/truth/','/raw/','/answers/','long_job','joint_long','cm1164','commute_1164','pb1160','pbank2_1160','m69_queue_1082')):continue
        sha=fields[0].split()[3]
        if sha!='0'*40:blobs.setdefault(sha,[]).append(dict(commit=commit,path=path))
    ids=set();hashes=set()
    def walk(x,k=''):
        if isinstance(x,dict):
            for kk,v in x.items():walk(v,kk.lower())
        elif isinstance(x,list):
            if re.search(r'book|(?:^|_)(?:reserved|used|selected|source|gutenberg|pg)(?:_ids?)?$',k):ids.update(v for v in x if type(v)is int and 10<v<100000)
            for v in x:walk(v,k)
        elif type(x)is int and k in ('book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id'):ids.add(x)
        elif isinstance(x,str):
            ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_|A30_)(\d{3,6})',x)));hashes.update(re.findall(r'\b[0-9a-f]{64}\b',x))
    proc=subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    payload,_=proc.communicate(('\n'.join(blobs)+'\n').encode(),timeout=90);assert proc.returncode==0;offset=0
    for expected in blobs:
        end=payload.index(b'\n',offset);hdr=payload[offset:end].decode().split();assert hdr[:2]==[expected,'blob']
        size=int(hdr[2]);raw=payload[end+1:end+size+1];offset=end+size+2;walk(json.loads(raw))
    assert offset==len(payload)
    write(G/'freshness.json',dict(origin_main=head,blobs=blobs,ids=sorted(ids),hashes=sorted(hashes)))
    candidates=[bid for bid in range(30300,30400) if bid not in ids]
    initial=dict(step=1165,lane=2,start=START.isoformat(),origin_main=head,pilot_seeds=[1165100000,1165100001],pilot_null_seeds=[1165150000,1165150001],gate_seeds=list(range(1165400000,1165400004)),gate_null_seeds=list(range(1165450000,1165450004)),Eye_parent_null_seeds=list(range(1165300000,1165300004)),reserved_ids=candidates,metadata_blobs=len(blobs),freshness_inventory=pin(G/'freshness.json'),scope='All reachable safe committed reservation versions, including available1151–1164. In-flight uncommitted reservations unavailable; forbidden other-task metadata excluded without opening.')
    write(R/'RESERVATIONS1165.json',dict(initial,status='RESERVED_BEFORE_ACQUISITION'))
    books=[];rejected=[]
    for bid in candidates:
        if len(books)==6:break
        url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
        try:
            raw=urllib.request.urlopen(url,timeout=12).read();text=raw.decode('utf-8-sig');assert re.search(r'(?m)^Language:\s*English',text),'NON_ENGLISH'
            lo=re.search(r'\*\*\* START OF .*?\*\*\*',text);hi=re.search(r'\*\*\* END OF .*?\*\*\*',text);assert lo and hi
            body=unicodedata.normalize('NFC',text[lo.end():hi.start()].lower());norm=''.join(c for c in body if c in ABC);collapsed=' '.join(re.sub('[^a-z ]+',' ',body).split());assert len(norm)>30000
            hs=[hashlib.sha256(x).hexdigest() for x in (raw,norm.encode(),collapsed.encode())];assert not set(hs)&hashes,'HISTORICAL_HASH_OVERLAP'
            (G/f'books/pg{bid}.txt').write_bytes(raw);(G/f'books/A27_{bid}.txt').write_text(norm)
            books.append(dict(book=bid,url=url,title=re.search(r'(?m)^Title:\s*(.*)',text)[1],characters=len(norm),raw_sha256=hs[0],normalized_sha256=hs[1],collapsed_sha256=hs[2]))
        except Exception as exc:rejected.append(dict(book=bid,reason=str(exc)))
    assert len(books)==6,('PUBLIC_BOOK_POOL_INCOMPLETE',len(books))
    write(R/'RESERVATIONS1165.json',dict(initial,status='RESERVED_BEFORE_PLANTS',books=books,reserved_ids=[b['book'] for b in books],roles=dict(pilot=[b['book'] for b in books[:2]],gate=[b['book'] for b in books[2:]]),rejected=rejected))
    inc=G/'include';inc.mkdir(exist_ok=True);header=inc/'json.hpp';header.write_bytes((Path('/Users/vycdev/code/NoitaEyePuzzle/generated/tc1159/include/json.hpp')).read_bytes())
    base=Path(importlib.util.find_spec('z3').origin).parent
    command=['clang++','-O2','-std=c++17','-fintegrated-cc1','-I'+str(inc),'-I'+str(base/'include'),str(ROOT/'scripts/tc2_1165_e1.cpp'),'-L'+str(base/'lib'),'-lz3','-Wl,-rpath,'+str(base/'lib'),'-o',str(G/'e1')]
    t=time.monotonic();subprocess.run(command,check=True,timeout=120)
    write(R/'BUILD_E1_1165.json',dict(command=command,seconds=time.monotonic()-t,source=pin(ROOT/'scripts/tc2_1165_e1.cpp'),header=pin(header),binary=pin(G/'e1'),z3_library=dict(path=str(base/'lib/libz3.dylib'),sha256=hashlib.sha256((base/'lib/libz3.dylib').read_bytes()).hexdigest())))
    write(R/'STAGE0_1165.json',dict(status='PASS',pins=pins,monitor=pin(R/'MONITOR_PREFLIGHT1165.json'),adapter='Exact COUNT1152 endpoint ball: radius2 means0or2canonical ascending-maximum insertion swaps; same parity/no-double/frame. No local-neighbourhood restriction is imposed.',books=[b['book'] for b in books],workers=1,no_Eye_reads=True))
    clock('stage0_checkpoint')
if __name__=='__main__':main()
