"""Read-only administrative pins, fresh public books, and lane-1 ledger folds."""
from m99_1163_common import *
import urllib.request, unicodedata
def setup():
    clock('stage0_start')
    head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    prior_ids=set();prior_hashes=set();inventory=[]
    def collect(x,key=''):
        if isinstance(x,dict):
            for k,v in x.items():collect(v,k.lower())
        elif isinstance(x,list):
            if any(t in key for t in ('used_ids','reserved_ids','candidate_ids','book_ids','source_ids')):
                prior_ids.update(v for v in x if isinstance(v,int))
            for v in x:collect(v,key)
        elif isinstance(x,int) and key in ('book','bid','book_id','gutenberg_id'):prior_ids.add(x)
        elif isinstance(x,str):
            prior_ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|A27_)(\d{2,6})',x)))
            prior_hashes.update(re.findall(r'\b[a-f0-9]{64}\b',x))
    # Explicit protected-lane exclusion wins over the general reservation census.
    metadata=subprocess.check_output(['git','ls-files','results/*/RESERV*.json','results/*/SOURCES*.json','results/*/FRESHNESS*.json'],text=True).splitlines()
    metadata=[p for p in metadata if len(Path(p).parts)==3 and not any(t in p.lower() for t in ('af1162','affname2_1162','pb1160','pbank2_1160','longjob','long_job','queue','marathon99'))]
    blobs=subprocess.check_output(['git','rev-list','--objects','--all','--',*metadata],text=True).splitlines()
    seen=set()
    for line in blobs:
        if ' ' not in line:continue
        sha,path=line.split(' ',1)
        if path not in metadata or sha in seen:continue
        seen.add(sha)
        raw=subprocess.check_output(['git','cat-file','blob',sha])
        try:collect(json.loads(raw))
        except (ValueError,TypeError):continue
        inventory.append(dict(path=path,git_blob=sha,sha256=hashlib.sha256(raw).hexdigest()))
    write(G/'reservation_inventory.json',dict(rows=inventory,ids=sorted(prior_ids),hashes=sorted(prior_hashes)))
    books=[];attempts=[]
    for bid in range(75000,78000):
        if bid in prior_ids:continue
        if len(books)==8:break
        if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()>1100:break
        url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8'
        try:
            raw=urllib.request.urlopen(url,timeout=10).read();text=raw.decode('utf-8-sig')
            title=re.search(r'^Title:\s*(.+)$',text,re.M);lang=re.search(r'^Language:\s*(.+)$',text,re.M)
            title=title.group(1).strip() if title else '?';lang=lang.group(1).strip() if lang else '?'
            if lang!='English' or any(w in title.lower() for w in ('poems','verse','dictionary','catalogue','drama')):
                attempts.append(dict(book=bid,status='SOURCE_SKIP',title=title,language=lang));continue
            a=re.search(r'\*\*\* START OF .*?\*\*\*',text,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',text,re.I)
            if not (a and z):continue
            normalized=unicodedata.normalize('NFKD',text[a.end():z.start()].lower()).encode('ascii','ignore').decode()
            normalized=re.sub('[^a-z]+',' ',normalized).strip()
            if len(normalized)<20000:continue
            assert hashlib.sha256(raw).hexdigest() not in prior_hashes and hashlib.sha256(normalized.encode()).hexdigest() not in prior_hashes
            rp=G/f'books/PG{bid}.raw.txt';np=G/f'books/PG{bid}.txt';rp.write_bytes(raw);np.write_text(normalized)
            books.append(dict(book=bid,title=title,language=lang,url=url,raw=pin(rp),normalized=pin(np)))
            attempts.append(dict(book=bid,status='RESERVED_USED',title=title));print('BOOK',bid,title,flush=True)
        except Exception as e:attempts.append(dict(book=bid,status='FETCH_ERROR',error=str(e)))
    assert len(books)==8,'Fresh public book availability/time blocker'
    write(R/'SOURCES1163.json',dict(books=books,attempts=attempts,normalization='NFKD ASCII lowercase a-z; all other runs to one space; strip; Gutenberg body only'))
    write(R/'RESERVATIONS1163.json',dict(origin_pin=head,books=[b['book'] for b in books],book_hashes=[b['normalized']['sha256'] for b in books],prior_metadata_blobs=len(inventory),inventory=pin(G/'reservation_inventory.json'),excluded='Explicitly protected1160and1162metadata, protected long-job and queue. Freshness conditional on the accessible committed metadata; not certified against excluded or uncommitted records.',seeds=dict(plants=[1163100000,1163100001],nulls=[1163150000,1163150001],gate=list(range(1163400000,1163400004)),gate_null=list(range(1163450000,1163450004)),eye_parent_null=list(range(1163300000,1163300004)),copy=list(range(1163200000,1163200008)))))
    files=['AGENTS.md','notes/IDEAS.md','README.md','data/research-map.json','notes/AFFNAME_20261107.md','notes/TCDEC3_20261107.md']
    files += [f'notes/MARATHON{i}_20261106.md' for i in range(90,98)]+['notes/MARATHON98_20261107.md']
    files += ['scripts/'+p for p in ('m98_1158_limit.py','m96_1141_countgate.py','sd1151_sourcesat.py','sd1151_backtrack.py','sd1151_common.py','sd1151_models.py','rt1065_native.cpp','m61_core751.cpp','rt1065_screen.py','m98_1158_nat.py','cy1135_measure.py','m86_1084_nulls.py')]
    pins=[]
    for rel in files:
        src=ROOT/rel;dst=G/'pinned'/rel;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(src.read_bytes());pins.append(pin(src))
    write(R/'PINS1163.json',dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),origin_pin=head,files=pins,eye_imports=0,numerical_workers=1,child_memory_cap=6*1024**3,owned=['scripts/m99_1163_*','generated/m99_1163/','results/marathon99_1163_20261107/','notes/MARATHON99_20261107.md','lane1sharedledger'],protected=['af1162','affname2_1162_*','pb1160','pbank2_1160_*','long-job copy','results/m69_queue_1082/generated/','scratch/']))
    fold()
    clock('stage0_complete',books=[b['book'] for b in books],folds=[1156,1158,1161])
def fold():
    ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();folds=[]
    for step in (1156,1158,1161):
        p=ROOT/f'notes/pending/step{step}_IDEAS_ROWS.md';body=p.read_text()
        # Handoff links were relative to notes/pending; make them ledger-relative.
        body=body.replace('(../../results/','(../results/').replace('(../ROTALG_','(ROTALG_').replace('(../MARATHON98_','(MARATHON98_')
        folds.append(f'\n<!-- FOLDED_STEP{step} -->\n'+body+'\n')
        p.unlink()
    summary='''<!-- BEGIN_DAILY_STEP1163 -->
## Daily summary — November 7, 2026, step 1163

We brought the three completed surveys into the shared record and retained every unfinished search as unresolved.
The earlier card search passed its small checks but did not finish the full message recovery trials.
Two numerical designs recovered their practice messages and then rejected the real messages in the same range as random text.
No readable Eye text appeared in those runs, and a separate naming search was stopped by its unavailable memory monitor.
The new survey first tests whether each proposed cipher can reproduce the repeated and relabelled passages seen in the puzzle.
<!-- END_DAILY_STEP1163 -->

'''
    extra='''
<!-- RECORDED_STEP1159 -->
## Step 1159 — TCDEC3 exact card-search follow-up

| Tier | Hypothesis and test | Expected observation | Result | Numerical receipt |
|---|---|---|---|---|
|1|Explicit finite deck states and a structured three-block arm; exact small-puzzle key sets and fresh opening ladder.|A useful full-size recovery rung or exact legality verdict.|UNCLEAR: all six first-plant rungs WALL; no gate; one frozen Eye call CAPPED; no readable text.|Six exact complete-key controls, two faults and one mutant pass; L* not established. [Report](TCDEC3_20261107.md), [ladder](../results/tcdec3_1159_20261107/LADDER1159.json).|

The TC decoder line rests under the present owner direction; its earlier proposed continuation is historical.
'''
    ledger.write_text(summary+old+''.join(folds)+extra)
    (ROOT/'README.md').write_text('''# Noita Eye Messages

**No readable Eye text has been recovered. MARATHON99 now requires a positive copy-structure screen before decoding.**

The completed forward-rotor trial recovered both supplied-plaintext plants, but shorter openings and ciphertext-only recovery hit search walls. The two Marathon98 numerical designs passed four-of-four exact synthetic gates, then rejected the Eyes within matched random-text bands. The free-naming follow-up remains unresolved because its process monitor was unavailable. TCDEC3 passed all six reduced exact checks; its six first-plant rungs and one Eye legality call remain capped, and that decoder line now rests.

Steps 1156, 1158 and 1161 are folded into the lane-1 ledger, and step 1159 is recorded. The active survey uses fresh public books, one numerical worker and an explicit memory supervisor. All stages before the final freeze use synthetic inputs only.

[Current survey](notes/MARATHON99_20261107.md) · [Forward rotor](notes/ROTALG_20261107.md) · [Marathon98](notes/MARATHON98_20261107.md) · [Free naming](notes/AFFNAME_20261107.md) · [TCDEC3](notes/TCDEC3_20261107.md) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

NEXT: Complete positive copy-structure admission on fresh synthetic messages before selecting exact decoders.
''')
    (ROOT/'notes/MARATHON99_20261107.md').write_text('''# MARATHON99 — step 1163, lane 1

Start **2026-11-07T02:51:56Z**; hard deadline **06:21:56Z**. All elapsed seconds count as awake on the owner-declared nonsleeping Mac. One numerical worker, one thread; every slow child is timed, monitored against 6 GiB, killed when needed, and reaped. Stages 0–3 are synthetic only; no Eye packet read or hash before a pushed final freeze. The owner 98% plus proven-equivalence gate remains unchanged.

## Stage 0

The three resource preflights pass: 200 MiB exits, the 1 GiB test cap kills the larger child for MEMORY, and the 3 s cap kills the sleeping child for TIME. The own-child libproc monitor requires three consecutive read failures before a fault; one rerun then self-reporting fallback is implemented. Receipts record peak RSS and wait4 ru_maxrss. No external process tools, rlimits or other-process intervention are used.

Steps 1156, 1158 and 1161 are folded into IDEAS and README; step 1159 is recorded. The running step 1160/1162 handoffs remain untouched. Freshness is checked read-only against safe committed source/reservation metadata, with explicitly protected lanes excluded and this limitation retained. No private fixture, scratch search, historical answer, protected long-job data, other-clone write, game/login, external research post/contact, installation, system/power change or event-log access occurs.
''')
    subprocess.run([PY,'scripts/build_research_map.py'],check=True)
    subprocess.run(['node','tests/test_research_map.cjs'],check=True)
if __name__=='__main__':setup()
