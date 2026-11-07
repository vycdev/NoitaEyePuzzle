"""Reservation metadata only; fresh public prose; no Eye contents."""
from cm1164_common import *
import urllib.request,unicodedata
def setup():
    clock('stage0_start')
    pre=[]
    for mode,cap,mem,expected in [('small',10,6*1024**3,'EXIT'),('large',15,1024**3,'MEMORY'),('sleep',3,6*1024**3,'TIME')]:
        row=child('scripts/m99_1163_dummy.py',[mode],cap,'preflight_'+mode,mem);assert row['reason']==expected,row;pre.append(row)
    write(R/'MONITOR_PREFLIGHT1164.json',dict(status='PASS',children=pre,external_process_tools=False,rlimits=False))
    paths=subprocess.check_output(['git','ls-files','results/*/RESERV*.json','results/*/SOURCES*.json','results/*/FRESHNESS*.json'],text=True).splitlines()
    paths=[p for p in paths if len(Path(p).parts)==3 and not any(x in p.lower() for x in ('af1162','affname2_1162','pb1160','pbank2_1160','longjob','long_job','queue'))]
    ids=set();hashes=set();inventory=[]
    def collect(x,k=''):
        if isinstance(x,dict):
            for a,b in x.items():collect(b,a.lower())
        elif isinstance(x,list):
            if any(a in k for a in ('used_ids','reserved_ids','candidate_ids','book_ids','books','source_ids')):ids.update(a for a in x if isinstance(a,int))
            for a in x:collect(a,k)
        elif isinstance(x,int) and k in ('book','bid','book_id','gutenberg_id'):ids.add(x)
        elif isinstance(x,str):
            ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|A27_)(\d{2,6})',x)));hashes.update(re.findall(r'\b[a-f0-9]{64}\b',x))
    for p in paths:
        raw=(ROOT/p).read_bytes()
        try:collect(json.loads(raw))
        except ValueError:continue
        inventory.append(pin(ROOT/p))
    write(G/'reservation_inventory.json',dict(files=inventory,ids=sorted(ids),hashes=sorted(hashes)))
    books=[];attempts=[]
    for bid in range(75100,78000):
        if bid in ids:continue
        if len(books)==8:break
        assert (dt.datetime.now(dt.timezone.utc)-START).total_seconds()<1050,'Stage0source time allowance'
        url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8'
        try:
            raw=urllib.request.urlopen(url,timeout=10).read();text=raw.decode('utf-8-sig')
            title=re.search(r'^Title:\s*(.+)$',text,re.M);lang=re.search(r'^Language:\s*(.+)$',text,re.M)
            title=title[1].strip() if title else '?';lang=lang[1].strip() if lang else '?'
            if lang!='English' or any(w in title.lower() for w in ('poems','verse','dictionary','catalogue','drama')):
                attempts.append(dict(book=bid,status='SKIP',title=title,language=lang));continue
            a=re.search(r'\*\*\* START OF .*?\*\*\*',text,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',text,re.I)
            assert a and z
            norm=unicodedata.normalize('NFKD',text[a.end():z.start()].lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',norm).strip();assert len(norm)>20000
            assert not {hashlib.sha256(raw).hexdigest(),hashlib.sha256(norm.encode()).hexdigest()}&hashes
            rp=G/f'books/PG{bid}.raw.txt';np=G/f'books/PG{bid}.txt';rp.write_bytes(raw);np.write_text(norm)
            books.append(dict(book=bid,title=title,url=url,raw=pin(rp),normalized=pin(np)))
            attempts.append(dict(book=bid,status='RESERVED',title=title));print('BOOK',bid,title,flush=True)
        except Exception as e:attempts.append(dict(book=bid,status='FETCH_OR_SOURCE_SKIP',error=str(e)))
    assert len(books)==8
    write(R/'SOURCES1164.json',dict(books=books,attempts=attempts,normalization='Gutenbergbody;NFKDASCIIlowercase;a-zplusspace;allother runs collapsed'))
    seeds=dict(commutation=list(range(1164200000,1164200032)),plants=list(range(1164100000,1164100002)),nulls=list(range(1164150000,1164150002)),gate=list(range(1164400000,1164400004)),gate_nulls=list(range(1164450000,1164450004)),eye_parent_nulls=list(range(1164300000,1164300004)))
    write(R/'RESERVATIONS1164.json',dict(books=[b['book'] for b in books],seeds=seeds,inventory=pin(G/'reservation_inventory.json'),checked_steps=list(range(1151,1164)),limits='Committed safe reservation metadata only.1160/1162protectedpaths and all longjob aliases excluded by task; no claim against uncommitted or protected metadata.',before_any_packet=True))
    files=['AGENTS.md','scripts/m61_core751.cpp','scripts/rt1065_native.cpp','scripts/rt1065_screen.py','scripts/rt1065_controls.py','scripts/cc1071_rule.py','scripts/cc1071_plants.py','scripts/rt1052_physical.py','scripts/m82_1061_models.py','scripts/m99_1163_measure.py','scripts/m99_1163_models.py','scripts/m99_1163_admission.py','scripts/m99_1163_limit.py','results/copy_cores_1071_20261105/CERTRULE1071.json','scripts/tp1057_fold.py','scripts/m96_1141_countgate.py','scripts/sd1151_common.py']
    write(R/'PINS1164.json',dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),files=[pin(ROOT/p) for p in files],origin_pin=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),eye_sha_metadata_only=PACKET_SHA,owned=['scripts/cm1164_*','generated/cm1164','results/commute_1164_20261107','notes/COMMUTE_20261107.md','lane1ledger'],input_rule='Exactnamedcode/receipts, safecommittedreservationmetadata,ownsynthetics;public933onceaftereachauthorizedfreeze; no historical answer or private fixture'))
    folds()
    (ROOT/'notes/COMMUTE_20261107.md').write_text('# COMMUTE — step 1164, lane 1\n\nStart **2026-11-07T03:22:20Z**; hard deadline **06:52:20Z**. All elapsed time counts as measured awake time on the owner-declared nonsleeping Mac. One numerical worker and one library thread; all slow calls are timed, monitored own children capped at 6 GiB and reaped. The owner 98% plus proven-equivalence gate is unchanged.\n\nStage 0: all three resource preflights pass. Fresh public books and seed ranges are reserved before packet generation. Step 1163 is already present in IDEAS/README/map; the running 1160 and 1162 handoffs remain untouched. Initial filename-only discovery was broader than the exact-path rule; no protected content was opened or hashed. Subsequent reads use named allowlists.\n')
    mapchecks();clock('stage0_complete',books=[b['book'] for b in books]);checkpoint('stage0 supervisor preflight pins reservations and ledger audit')
if __name__=='__main__':setup()
