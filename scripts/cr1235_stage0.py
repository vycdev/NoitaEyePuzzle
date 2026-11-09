"""Administrative reservation audit and pinned tools; no Eye/parent payloads."""
from cr1235_common import *
import html, unicodedata, urllib.request

def norm(s):
    return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(s).lower().replace('w','v')).encode('ascii','ignore').decode()).strip()

def audit():
    revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    # Filename-only administrative discovery is explicitly requested. Do not
    # descend into scratch/raw/truth or read any scientific 1233/1234 files.
    paths=[]
    for p in subprocess.check_output(['git','ls-files','-z','results','notes','data','scripts']).decode().split('\0'):
        if p and 'reservation' in Path(p).name.lower():paths.append(p)
    nums=set();strings=set();titles=set();seeds=set();intervals=[];meta=[]
    def visit(x,k=''):
        if isinstance(x,dict):
            for a,b in x.items():visit(b,a)
        elif isinstance(x,list):
            if 'seed' in k.lower() and len(x)==2 and all(type(a)==int for a in x) and x[0]<=x[1]:intervals.append(x)
            for a in x:visit(a,k)
        elif type(x)==int:
            if 0<x<100000:nums.add(x)
            if 'seed' in k.lower():seeds.add(x)
        elif isinstance(x,str):
            strings.add(x)
            if 'title' in k.lower():titles.add(norm(x))
            # Full numeric tokens only, never substring membership (e.g. 12/123).
            for t in re.findall(r'(?i)(?:/ebooks/|/epub/|\bPG)([0-9]+)(?![0-9])',x):nums.add(int(t))
            if 'seed' in k.lower():
                seeds.update(int(t)for t in re.findall(r'(?<!\d)\d{6,}(?!\d)',x))
    for name in sorted(paths):
        raw=(ROOT/name).read_bytes()
        try:visit(json.loads(raw))
        except (ValueError,UnicodeError):
            text=raw.decode('utf-8');strings.update(re.findall(r'WS:[^\s"<>]+|(?i:PG)\d+|https?://[^\s"<>]+',text))
            nums.update(int(t)for t in re.findall(r'(?i)(?:/ebooks/|/epub/|\bPG)([0-9]+)(?![0-9])',text))
        meta.append(dict(path=name,bytes=len(raw),sha256=sha(raw)))
    x=dict(revision=revision,metadata=meta,numeric_IDs=sorted(nums),exact_strings=sorted(strings),normalized_titles=sorted(titles),seeds=sorted(seeds),seed_intervals=intervals)
    write(G/'reservation_audit.json',x)
    return x

def main():
    setup();clock('stage0_start');free=disk('stage0');status=job_status('stage0')
    au=audit();nums=set(au['numeric_IDs']);ss=set(au['exact_strings']);titles=set(au['normalized_titles'])
    seedrange=[612350000000,612350999999]
    assert not any(seedrange[0]<=s<=seedrange[1]for s in au['seeds'])
    assert all(seedrange[1]<a or b<seedrange[0]for a,b in au['seed_intervals'])
    books=[]
    pool=read(ROOT/'results/tknear_1229_20261109/SOURCE_POOL1229.json')
    for b in pool['candidates']:
        if b['book'] in ss or norm(b['title'])in titles or b['body']['bytes']<20000:continue
        old=ROOT/b['body']['path']
        if not old.exists():old=Path('/Users/vycdev/code/NoitaEyePuzzle')/b['body']['path']
        if not old.exists():continue
        raw=old.read_bytes();assert sha(raw)==b['body']['sha256'] and len(raw)==b['body']['bytes']
        dest=G/f'books/FI{len(books)}.body.txt';dest.write_bytes(raw)
        books.append(b|dict(body=pin(dest),donor=str(old),role='fresh_FI',prior_pool='SOURCE_POOL1229'))
        if len(books)==2:break
    assert len(books)==2,'TWO_UNRESERVED_FINNISH_PROSE_SOURCES_REQUIRED'
    attempts=[]
    for bid in range(75450,75800):
        if bid in nums:continue
        assert clock('stage0_public_source')<850,'STAGE0_15_MIN_LIMIT'
        try:
            rp=G/f'books/PG{bid}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
            if not rp.exists():rp.write_bytes(urllib.request.urlopen(url,timeout=20).read())
            text=rp.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',text);z=re.search(r'\*\*\* END OF .*?\*\*\*',text);assert a and z
            head=text[:a.start()];title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip()
            assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English'
            assert norm(title)not in titles
            body=text[a.end():z.start()];counts=collections.Counter(re.findall('[a-z]+',body.lower()))
            assert len(body)>30000 and counts['the']>30 and counts['and']>30
            bp=G/f'books/PG{bid}.body.txt';bp.write_text(body)
            books.append(dict(book=bid,language='EN',title=title,url=url,raw=pin(rp),body=pin(bp),role='fresh_EN'))
            if len(books)==4:break
        except Exception as e:attempts.append(dict(book=bid,error=repr(e)))
    assert len(books)==4
    dump('SOURCES1235',dict(utc=utc(),books=books,attempts=attempts,normalization='Unchanged1220 A27 NFKD ascii lowercase and space; original Finnish OCR/spelling retained before normalization'))
    dump('RESERVATIONS1235',dict(utc=utc(),selected=books,seeds=dict(reserved=seedrange,plants=[612350000000,612350000031],decoys=[612350100000,612350100031],rehearsal=[612350200000,612350200099]),audit=pin(G/'reservation_audit.json'),reservation_files=len(au['metadata']),metadata=au['metadata'],match_rule='case-insensitive RESERVATION substring in filename, any suffix; exact ID/string tokens and normalized full titles, no substring ID tests',source_ID_and_title_disjoint=True,seed_intervals_disjoint=True,no_plants=True))
    paths=['scripts/cd1186_solver.cpp','scripts/cd1186_solver_fullfirst.cpp','scripts/cd1186_afhost.cpp','generated/cd1186/cd1186_solver','scripts/cj1220_model.py','scripts/cj1220_runtime.py','scripts/cj1220_sources.py','scripts/cj1220_pilot.py','scripts/cj1220_prefilter.py','scripts/cf1232_job.py','scripts/cf1232_jobcheck.py','scripts/cf1232_readability.py','scripts/cf1232_common.py','results/copyfree_1232_20261109/JOBCOLLECT_FREEZE1232.json','results/copyfree_1232_20261109/JOBCOLLECT_REPLAY_CONTROLS1232.json','results/cribjob2_1220_20261109/FREEZE_JOB1220.json','results/cribjob2_1220_20261109/PILOT1220.json','results/cribjob2_1220_20261109/PILOT_FREEZE1220.json','results/marathon104_1193_20261108/BANK1193.jsonl','results/marathon104_1193_20261108/DECOYS1193.jsonl','results/small_key_longjob_20261102/READABILITY_V3.md']
    pins=[pin(ROOT/p)for p in paths];assert pins[-1]['sha256']==RULE
    old=read(ROOT/'results/cribjob2_1220_20261109/PINS1220.json')
    bypath={x['path']:x for x in old['verified']}
    for e in pins:
        if e['path']in bypath:assert e==bypath[e['path']],e['path']
    freeze=read(ROOT/'results/copyfree_1232_20261109/JOBCOLLECT_FREEZE1232.json');assert pin(ROOT/'scripts/cf1232_job.py')==freeze['collector']
    dump('PINS1235',dict(utc=utc(),start=START.isoformat(),deadline=DEADLINE.isoformat(),pins=pins,A27_v3_SHA=RULE,collector_reused_unchanged=True,Eye_parent_payloads_read=0,workers=1 if ' running,'in status else 2,owned_paths=['scripts/cr1235_*','results/cribrecap_1235_20261109','generated/cr1235','notes/CRIBRECAP_20261109.md','notes/pending/step1235_IDEAS_ROWS.md']))
    (ROOT/'notes/CRIBRECAP_20261109.md').write_text('# CRIBRECAP — step 1235, lane 3\n\nStart '+START.isoformat()+'; hard deadline '+DEADLINE.isoformat()+'. All UTC elapsed is charged as awake time on the owner-declared nonsleeping Mac. One single-thread numerical worker while cribmenu_job_1220 runs, at most two after it ends, one after the new job starts.\n\nStage 0 reserves two English and two Finnish prose sources and all seeds before plants. PINS1235 verifies the unchanged decoder, encrypter, A27 v3 and the frozen 1232 collection procedure. No Eye or parent payloads have been opened. Shared ledgers and other lanes’ scientific files remain untouched.\n')
    dump('STAGE0_1235',dict(utc=utc(),seconds=clock('stage0_done'),free_bytes=free,runner=status,books=4,reservation_files=len(au['metadata']),Eye_parent_payloads_read=0))
    checkpoint('stage0 pins and fresh reservations before plants')

if __name__=='__main__':main()
