"""Pins, resource preflight, administrative reservations; no Eye reads."""
from m100_1169_common import *
import urllib.request, unicodedata

def main():
    clock('stage0_start')
    head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    rows=[]
    for mode,cap,memory in [('small',20,1024**3),('large',20,1024**3),('sleep',3,1024**3)]:
        x=child('scripts/m100_1169_dummy.py',[mode],cap,'preflight_'+mode,memory)
        expected={'small':'EXIT','large':'MEMORY','sleep':'TIME'}[mode]
        rows.append(dict(test=mode,expected=expected,observed=x['final']['reason'],passed=x['final']['reason']==expected,monitor=x))
    write(R/'PREFLIGHT1169.json',dict(rows=rows,passed=all(x['passed'] for x in rows)))
    assert all(x['passed'] for x in rows)
    prior_ids=set();prior_hashes=set();inventory=[]
    def collect(x,key=''):
        if isinstance(x,dict):
            for k,v in x.items():collect(v,k.lower())
        elif isinstance(x,list):
            if any(t in key for t in ('used_ids','reserved_ids','candidate_ids','book_ids','source_ids','books')):prior_ids.update(v for v in x if isinstance(v,int))
            for v in x:collect(v,key)
        elif isinstance(x,int) and key in ('book','bid','book_id','gutenberg_id'):prior_ids.add(x)
        elif isinstance(x,str):
            prior_ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|A27_)(\d{2,6})',x)))
            prior_hashes.update(re.findall(r'\b[a-f0-9]{64}\b',x))
    metadata=subprocess.check_output(['git','ls-files','results/*/RESERV*.json','results/*/SOURCES*.json','results/*/FRESH*.json'],text=True).splitlines()
    metadata=[p for p in metadata if len(Path(p).parts)==3 and not any(t in p.lower() for t in ('zsucc','zs1167','tcpath','tp1168','longjob','long_job','m69_queue','marathon100'))]
    objects=subprocess.check_output(['git','rev-list','--objects','--all','--',*metadata],text=True).splitlines();seen=set()
    for line in objects:
        if ' ' not in line:continue
        sha,path=line.split(' ',1)
        if path not in metadata or sha in seen:continue
        seen.add(sha);raw=subprocess.check_output(['git','cat-file','blob',sha])
        try:collect(json.loads(raw))
        except (ValueError,TypeError):continue
        inventory.append(dict(path=path,git_blob=sha,sha256=hashlib.sha256(raw).hexdigest()))
    write(G/'reservation_inventory.json',dict(rows=inventory,ids=sorted(prior_ids),hashes=sorted(prior_hashes)))
    books=[];attempts=[]
    for bid in range(62000,65000):
        if bid in prior_ids:continue
        if len(books)==8:break
        assert (dt.datetime.now(dt.timezone.utc)-START).total_seconds()<1150
        url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8'
        try:
            raw=urllib.request.urlopen(url,timeout=12).read();s=raw.decode('utf-8-sig')
            title=re.search(r'^Title:\s*(.+)$',s,re.M);lang=re.search(r'^Language:\s*(.+)$',s,re.M)
            title=title.group(1).strip() if title else '?';lang=lang.group(1).strip() if lang else '?'
            if lang!='English':attempts.append(dict(book=bid,status='SOURCE_SKIP',title=title,language=lang));continue
            a=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I)
            if not(a and z):continue
            s=unicodedata.normalize('NFKD',s[a.end():z.start()].lower()).encode('ascii','ignore').decode();s=re.sub('[^a-z]+',' ',s).strip()
            if len(s)<20000:continue
            rh=hashlib.sha256(raw).hexdigest();nh=hashlib.sha256(s.encode()).hexdigest()
            if rh in prior_hashes or nh in prior_hashes:attempts.append(dict(book=bid,status='HASH_ALREADY_USED'));continue
            rp=G/f'books/PG{bid}.raw.txt';np=G/f'books/PG{bid}.txt';rp.write_bytes(raw);np.write_text(s)
            books.append(dict(book=bid,title=title,language=lang,url=url,raw=pin(rp),normalized=pin(np)));print('BOOK',bid,title,flush=True)
        except Exception as e:attempts.append(dict(book=bid,status='FETCH_ERROR',error=str(e)))
    assert len(books)==8
    write(R/'SOURCES1169.json',dict(books=books,attempts=attempts,normalization='Gutenberg body; NFKD ASCII lowercase a-z, other runs to space; strip'))
    exclusion='The explicit never-read rule for zs1167/zsucc_1167 and tp1168/tcpath_1168 overrides the conflicting request to inspect their reservations. Freshness is certified against all other accessible committed administrative metadata, not those two protected reservations or uncommitted data.'
    write(R/'RESERVATIONS1169.json',dict(origin_pin=head,books=[b['book'] for b in books],book_hashes=[b['normalized']['sha256'] for b in books],prior_metadata_blobs=len(inventory),inventory=pin(G/'reservation_inventory.json'),rule_conflict=exclusion,seeds=dict(plants=list(range(1169100000,1169100002)),nulls=list(range(1169150000,1169150002)),gate=list(range(1169400000,1169400004)),gate_null=list(range(1169450000,1169450004)),eye_parent_null=list(range(1169300000,1169300004)),random_start=1169600000,development_start=1169200000)))
    kills=subprocess.check_output(['git','ls-files','results/*/KILL_TABLE*.json'],text=True).splitlines()
    files=['AGENTS.md','notes/IDEAS.md','data/research-map.json','notes/MARATHON98_20261107.md','notes/MARATHON99_20261107.md','notes/COMMUTE_20261107.md']+kills
    files+=['scripts/'+s for s in ['m98_1158_models.py','m98_1158_stage1.py','m99_1163_models.py','m99_1163_admission.py','m96_1141_countgate.py','sd1151_sourcesat.py','sd1151_backtrack.py','sd1151_common.py','m98_1158_nat.py','cm1164_measure.py','cc1071_rule.py','rt1065_screen.py','rt1065_native.cpp','m61_core751.cpp','m99_1163_limit.py']]
    pins=[]
    for rel in files:
        p=ROOT/rel
        if p.exists():
            dest=G/'pinned'/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(p.read_bytes());pins.append(pin(p))
    state=Path('/Users/vycdev/eyeloop/longjob/state').read_text().strip()
    write(R/'PINS1169.json',dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),origin_pin=head,files=pins,longjob_state=state,eye_imports=0,numerical_workers=1,threads=1,memory_per_child=6*1024**3,owned=['scripts/m100_1169_*','generated/m100_1169/','results/marathon100_1169_20261107/','notes/MARATHON100_20261107.md','notes/pending/step1169_IDEAS_ROWS.md'],protected_rule_conflict=exclusion))
    (ROOT/'notes/MARATHON100_20261107.md').write_text('# MARATHON100 — step 1169, lane 3\n\nStart **2026-11-07T08:16:48Z**; deadline **2026-11-07T11:46:48Z**. All elapsed seconds charged as awake. One numerical worker and one thread; 6 GiB per solver child. Stages 0–3 are synthetic only. Eye access requires a pushed FREEZE1169. The owner 98% plus proven-equivalence gate is unchanged.\n\nStage 0: the three own-child monitor preflights pass. Eight fresh public books reserved against accessible committed metadata. '+exclusion+'\n\nLong-job state at start: '+state+'.\n')
    write(R/'DEVELOPMENT_DISCLOSURES1169.json',dict(events=[dict(stage=0,event='The shell has no python alias; all execution uses the explicit venv interpreter. No scientific call ran in that failed launch.'),dict(stage=0,event='An initial filename-only inventory displayed protected-lane reservation names; their contents were never opened or hashed. Later administrative paths exclude both protected prefixes.')]))
    clock('stage0_complete',books=[b['book'] for b in books]);checkpoint('stage0 pins eight public reservations and monitor preflight')
if __name__=='__main__':main()
