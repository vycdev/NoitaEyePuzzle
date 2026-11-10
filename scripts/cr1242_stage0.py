"""Task-local metadata/reservation audit; no historical research code imports."""
from cr1242_io import *
import re, subprocess, unicodedata

def dump(name,obj):
    (OUT/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')

def tokens(obj, ids, titles):
    if isinstance(obj,dict):
        for k,v in obj.items():
            if re.search(r'title|work_name',k,re.I) and isinstance(v,str):
                titles.add(' '.join(unicodedata.normalize('NFKC',v).casefold().split()))
            tokens(v,ids,titles)
    elif isinstance(obj,list):
        for v in obj: tokens(v,ids,titles)
    elif isinstance(obj,str):
        ids.update(re.findall(r'(?<![\w])(?:PG[:_ -]?)?\d+(?![\w])',obj,re.I))
        for m in re.findall(r'WS:[^\n"\]}]+',obj): ids.add(m.strip())
    elif isinstance(obj,int): ids.add(str(obj))

if __name__=='__main__':
    checkpoint('stage0_metadata')
    names=subprocess.check_output(['git','ls-files','results/*/*RESERVATIONS*']).decode().splitlines()
    ids=set(); titles=set(); audit=[]
    for p in names:
        if '/cleanroom_1242_' in p: continue
        b=read(p,'explicit Stage 0 exact-token reservation exception through 1241')
        try: tokens(json.loads(b),ids,titles)
        except json.JSONDecodeError: pass
        audit.append(dict(path=p,sha256=hashlib.sha256(b).hexdigest()))
    numeric=set()
    for v in ids:
        if re.fullmatch(r'(?:PG[:_ -]?)?\d+',v,re.I): numeric.add(int(re.sub(r'\D','',v)))
    gen=ROOT/'generated/cr1242'
    (gen/'reserved.json').write_text(json.dumps(dict(ids=sorted(ids),numeric=sorted(numeric),titles=sorted(titles)),ensure_ascii=False))
    dump('RESERVATION_AUDIT1242.json',dict(files=audit,files_count=len(audit),numeric_count=len(numeric),titles_count=len(titles),utc=utc()))
    print('reservation files',len(audit),'numeric',len(numeric),'titles',len(titles))
    print('WS tokens',[x for x in sorted(ids) if x.startswith('WS:')])
    print('free PG 76000-76100',[x for x in range(76000,76101) if x not in numeric][:30])
    pending=subprocess.check_output(['git','ls-files','notes/pending/*_IDEAS_ROWS.md']).decode().splitlines()
    ledger=read('notes/IDEAS.md','explicit Stage 0 lane 1 housekeeping exception').decode()
    for p in pending:
        content=read(p,'explicit Stage 0 fold pending ledger rows exception').decode()
        ledger+='\n\n'+content.strip()+'\n'
        (ROOT/p).unlink()
    if pending: (ROOT/'notes/IDEAS.md').write_text(ledger)
    dump('LEDGER_FOLD1242.json',dict(utc=utc(),paths=pending,scope='snapshot at stage0_metadata'))
    print('ledger first lines',ledger[:1800])
