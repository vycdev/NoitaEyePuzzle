"""Exact metadata pins and fresh contrast reservations, never Eye bytes."""
from jc1215_common import *
import urllib.request
def books(x):
    if isinstance(x,dict):
        if isinstance(x.get('book'),(int,str)):yield str(x['book'])
        for k,v in x.items():
            if k.startswith(('excluded','used','metadata','reservation','audit','invalid','prior','historical')):continue
            if k=='books' and isinstance(v,list):
                for z in v:
                    if isinstance(z,(str,int)):yield str(z)
            yield from books(v)
    elif isinstance(x,list):
        for v in x:yield from books(v)
def main():
    clock('stage0');assert disk('stage0');watch(True)
    names=['results/basepre_1206_20261108/LONG_DECODER_FREEZE1206.json','results/m1red_1210_20261108/FREEZE_JOB1210.json','results/m1red_1210_20261108/basepre/FREEZE_JOB_EYE1210_M1_BEATTY17.json']
    old=read(ROOT/names[0]);f=read(ROOT/names[1]);checks=[]
    assert pin(ROOT/names[0])==f['original_freeze']
    for x in old['pins']+[old['engine']]:
        assert pin(ROOT/x['path'])==x,('PIN_CHANGED',x['path']);checks.append(x)
    for x in f['artifact_relocations']:
        for z in [x['copy'],x['original']]:assert pin(ROOT/z['path'])==z;checks.append(z)
    beat=read(ROOT/names[2]);assert beat['decoder']==pin(ROOT/names[1]);assert pin(JOB/'gate_M1_BEATTY17_RESULT.json')['sha256']==beat['gate']['sha256']
    dump('PINS1215',dict(status='PASS',utc=utc(),top=[pin(ROOT/n) for n in names],checks=checks,Eye_ciphertext_bytes_opened=0,job_read_only=True))
    paths=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main','results/']).decode().splitlines()
    paths=[p for p in paths if re.search(r'/(?:RESERVATIONS|SOURCES|GATE_SOURCES|PILOT_FREEZE|FREEZE_JOB|TAIL_PLAN|DECODER_FREEZE).*12(?:04|05|06|07|08|09|10|11|12|13|14).*json$',p)]
    used=set();audit=[]
    for p in paths:
        raw=subprocess.check_output(['git','show','origin/main:'+p]);bb=sorted(set(books(json.loads(raw))));used.update(bb);audit.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest(),active_books=bb))
    candidates=[244,315,421,422,423,424,425,426,427,428,429,430,431,432,433,434,435,436,437,438,439,440]
    chosen=[];attempts=[]
    for bid in candidates:
        if str(bid) in used:continue
        url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p=G/f'books/PG{bid}.raw.txt'
        try:
            if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=20).read())
            raw=p.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z
            header=raw[:a.start()];assert 'English' in re.search(r'^Language:\s*(.+)',header,re.M)[1]
            body=G/f'books/PG{bid}.body.txt';body.write_text(raw[a.end():z.start()]);assert body.stat().st_size>20000
            chosen.append(dict(book=bid,language='EN',title=re.search(r'^Title:\s*(.+)',header,re.M)[1],url=url,body=pin(body),raw=pin(p)))
            if len(chosen)==4:break
        except Exception as e:attempts.append(dict(book=bid,error=str(e)))
    assert len(chosen)==4,attempts
    dump('RESERVATIONS1215',dict(utc=utc(),books=chosen,seed_range=[1215000000,1215999999],metadata=audit,fetch_attempts=attempts,freshness='Against exact active1204–1214 committed reservations; four distinct fresh English books, no bilingual claim',packets=4))
    (ROOT/'notes/pending').mkdir(exist_ok=True)
    (ROOT/'notes/pending/step1215_IDEAS_ROWS.md').write_text('JOBCONTRAST1215 is in progress: frozen BEATTY17 root localization and design-legal synthetic contrasts; read-only BASEPRE publication watch. No Eye ciphertext bytes opened or new Eye fits performed.\n')
    (ROOT/'notes/JOBCONTRAST_20261109.md').write_text('# JOBCONTRAST — step1215, lane3\n\nStart 2026-11-09T02:03:24Z; 3.5h awake cap, 1200s closeout reserve. One numerical worker, one thread and6GiB per child; all new files task-local. No Eye ciphertext bytes opened. Stage0 pins and fresh books/seeds are recorded in PINS1215 and RESERVATIONS1215; read-only job checks in JOBWATCH1215.\n')
    clock('stage0_complete');checkpoint('stage0 frozen pins fresh books and read-only job watch')
if __name__=='__main__':main()
