"""Corrected freshness audit: filter protected names before metadata discovery."""
from sj1042_common import *
import subprocess, urllib.request, gzip, csv, io
DENY=['joint_long_964','jl964','longjob','long_job','/raw/','/truth/','/answers/']
def safe(p):return not any(x in p.lower() for x in DENY)
def main():
    clock('stage0_begin')
    pins=[ROOT/p for p in [
      'results/cl_short_1035_20261104/SCOPE_AUDIT1035.json',
      'results/finnish_readability_v4_20261102/PINS.json',
      'results/finnish_readability_v4_20261102/DESIGN_V4.md',
      'results/finnish_readability_v4_20261102/DESIGN_V4_FREEZE.json',
      'results/finnish_readability_v4_20261102/CALIBRATION.json',
      'results/finnish_readability_v4_20261102/STAGE_STATUS.json',
      'results/finnish_gate_a30_20261102/BOOKS_V32.json',
      'results/finnish_gate_a30_20261102/CALIBRATION.json',
      'results/language_naming_1013_20261104/MODELS1013.json',
      'scripts/lg1013_models.py','scripts/hy1019_engine.cpp',
      'scripts/hy1019_v3.py','scripts/rt1023_common.py',
      'scripts/finnish_gate925_readability.py','scripts/finnish_gate925_rule.py']]
    rows=[pin(p) for p in pins]
    assert sha(pins[2])=='66edf1027005bc907d74528b173c5a854237d59acf0975b60f2dda8b2d6e07dd'
    # The explicitly requested historical v3 document is unrelated to the protected active job.
    hist=ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md'
    rows.append(pin(hist));assert rows[-1]['sha256']=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
    write(R/'PINS1042.json',dict(files=rows,start_utc=START.isoformat(),eye_access=0,
        protected_job_access=0,implementation_policy='Task-local reimplementation; no imports with historical write side effects',
        initial_discovery_note='A scripts/hy1019_* filename inventory exposed an unrelated historical helper filename containing the generic forbidden alias; no helper content was read, hashed or executed. Future inventory excludes aliases before output.'))
    ids=set([64477,60577,53293,70141,56900,56902,56903,56904]);hashes=set();files=[];coverage=set();heads={}
    def scan(x):
        if isinstance(x,dict):
            for k,v in x.items():
                low=k.lower()
                if low in ['book','book_id','gutenberg_id','pg_id','pg','ebook_id'] and str(v).isdigit():ids.add(int(v))
                if low.endswith('ids') and any(z in low for z in ['used','reserved','book','source','gutenberg']):
                    vs=v if isinstance(v,list) else list(v) if isinstance(v,dict) else [v]
                    ids.update(int(z) for z in vs if str(z).isdigit())
                scan(v)
        elif isinstance(x,list):
            for v in x:scan(v)
        elif isinstance(x,str):
            if re.fullmatch('[0-9a-f]{64}',x):hashes.add(x)
            for pat in [r'gutenberg\.org/(?:ebooks|cache/epub)/(\d+)',r'\bpg(\d+)(?:[.\-/]|\b)']:
                ids.update(map(int,re.findall(pat,x,re.I)))
    clones=[ROOT.with_name('NoitaEyePuzzle')]+[ROOT.with_name('NoitaEyePuzzle-lane'+str(i)) for i in range(2,16)]
    for c in clones:
        if not (c/'.git').exists():continue
        heads[str(c)]=subprocess.check_output(['git','rev-parse','HEAD'],cwd=c,text=True).strip()
        # Git exclusions are applied before any filename reaches the reader/discovery pipeline.
        specs=['results']+[':(exclude,icase)*'+s+'*' for s in DENY[:4]]
        tracked=subprocess.check_output(['git','ls-files','-z','--',*specs],cwd=c,text=True).split('\0')
        candidates=[p for p in tracked if safe(p) and p.endswith('.json') and '/generated/' not in p]
        allow={p for p in candidates if re.search('RESERV|SOURCE|BOOK|FRESHNESS|MODELS|CORPUS|FREEZE|PROTOCOL|PINS',Path(p).name,re.I)}
        others=[p for p in candidates if p not in allow and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU',Path(p).name,re.I)]
        for k in range(0,len(others),250):
            batch=others[k:k+250]
            if not batch:continue
            z=subprocess.run(['git','grep','--threads=1','-I','-l','-e','"used_ids"','-e','"reserved_or_used_book_ids"','--',*batch],cwd=c,text=True,capture_output=True)
            assert z.returncode in [0,1];allow.update(p for p in z.stdout.splitlines() if safe(p))
        for rel in sorted(allow):
            assert safe(rel);p=c/rel
            if not p.is_file():continue
            try:scan(read(p))
            except (ValueError,UnicodeError):continue
            files.append(pin(p))
            coverage.update(n for n in [1004,*range(1006,1042)] if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',rel))
    write(G/'reservation_inventory.json',dict(files=files,ids=sorted(ids),hashes=sorted(hashes),heads=heads))
    write(R/'FRESHNESS1042.json',dict(inventory=pin(G/'reservation_inventory.json'),ids=sorted(ids),metadata_files=len(files),
         covered_steps=sorted(coverage),missing_steps=sorted({1004,*range(1006,1042)}-coverage),heads=heads,
         filter_before_discovery=True,protected_inputs_opened=False,excluded_owner_ids=[64477,60577,53293,70141,56900,56902,56903,56904]))
    p=G/'pg_catalog.csv.gz'
    if not p.exists():p.write_bytes(urllib.request.urlopen('https://www.gutenberg.org/cache/epub/feeds/pg_catalog.csv.gz',timeout=45).read())
    cat=list(csv.DictReader(io.StringIO(gzip.decompress(p.read_bytes()).decode('utf-8-sig'))))
    fresh=[r for r in cat if r.get('Language') in ['en','fi'] and int(r['Text#']) not in ids]
    write(G/'fresh_catalog.json',fresh)
    print('AUDIT',len(files),'metadata;',len(ids),'used/reserved IDs; coverage',sorted(coverage))
    for lang in ['en','fi']:
        pool=[r for r in fresh if r['Language']==lang]
        print('CATALOG',lang,len(pool))
        for r in (pool[-25:] if lang=='fi' else [r for r in pool if any(w in r['Title'].lower() for w in ['proverbs','chess','cookery','grammar','fables'])][-30:]):
            print(r['Text#'],r['Title'])
    clock('stage0_audit_complete')
if __name__=='__main__':main()
