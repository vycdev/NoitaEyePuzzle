import os, sys, signal, faulthandler, time, json, hashlib
from pathlib import Path
signal.alarm(0)
faulthandler.enable()
print('ENTRY842',time.time(),flush=True)
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'))
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[k]='1'
if sys.argv[1]=='probe':
    def interrupted(sig,frame):
        print('OWNED_INTERRUPT_COLLECTABLE',flush=True); raise SystemExit(130)
    signal.signal(signal.SIGINT,interrupted)
    print('PROBE_READY',flush=True)
    signal.pause()
    raise SystemExit(1)
from engine import construct
from consumer import consume
from interface import dumps,render,parse,sha,coordinates

FULL=[[3,n] for n in range(6)]+[[4,n] for n in range(5)]
SMALL=[[3,n] for n in range(3)]
CONTROLS=[
    ('legal_baseline','',SMALL,False,False),
    ('legal_covariance','',SMALL,True,False),
    ('legal_empty','',[[3,0]],False,False),
    ('legal_N1_N2','',[[N,n] for N in (1,2) for n in range(3)],False,False),
    ('legal_capped','',SMALL,False,True),
    *[(x,x,SMALL,False,False) for x in ('reset','neighbor','omit_invalid','distance3',
       'empty','nochange','zero','upper_achieve','report','verdict','cap_exact')]]

def run_one(out,route='A',fault='',domains=FULL,native=True,naming=False,capped=False):
    if out.exists(): raise RuntimeError('storage must be absent: '+str(out))
    out.mkdir(parents=True)
    c,rows,d,m=construct(route,domains,native,naming,fault,capped)
    source_errors=0
    for row in rows:
        if row[0]=='native': source_errors+=row[2]!=row[6]
    d['observer_native_errors']=source_errors
    report=render(c,rows,d)
    if fault=='report':
        altered=json.loads(json.dumps(rows))
        next(row for row in altered if row[0]=='center')[5]+=1
        report=render(c,altered,d)
    path=out/'REPORT.md'; path.write_text(report)
    # All rows are parsed before the first consumer/oracle check.
    pc,pr,pd=parse(path.read_text())
    m.add('labels',sum(coordinates(r) for r in rows)+sum(coordinates(r) for r in pr))
    m.add('parser',len(pr)+len(report.splitlines()))
    result=consume(pc,pr,pd,m)
    semantic=hashlib.sha256()
    for row in pr: semantic.update((dumps(row)+'\n').encode())
    m.add('labels',sum(coordinates(r) for r in pr))
    files={'CONTRACT.json':pc,'DECISION.json':pd,'CONSUMER.json':result,
           'INVARIANTS.json':result['invariants'],'METERS.json':m.d}
    for name,obj in files.items(): (out/name).write_text(dumps(obj)+'\n')
    seals={p.name:dict(bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(out.iterdir())}
    seals['semantic_stream']={'sha256':semantic.hexdigest(),'records':len(pr)}
    (out/'SEALS.json').write_text(dumps(seals)+'\n')
    return dict(route=route,fault=fault,accepted=result['accepted'],errors=result['errors'],
                checks=result['checks'],meters=m.d,seals=seals,
                invariants=result['invariants'],certificate_bounds=result['certificate_bounds'])

def main():
    job=sys.argv[1]; out=Path(sys.argv[2])
    if job=='controls':
        if out.exists(): raise RuntimeError('absent control storage required')
        out.mkdir(parents=True); summary=[]
        for name,fault,domains,naming,capped in CONTROLS:
            r=run_one(out/name,'A',fault,domains,False,naming,capped)
            r['name']=name; r['expected_accept']=not fault
            r['control_pass']=r['accepted']==r['expected_accept']
            # Semantic rejection required, never an exception/schema detector.
            summary.append(r)
        (out/'SUMMARY.json').write_text(dumps(summary)+'\n')
        print(dumps(dict(controls=len(summary),passed=sum(x['control_pass'] for x in summary))),flush=True)
        if not all(x['control_pass'] for x in summary): raise SystemExit(2)
    else:
        route='B' if job.endswith('_B') else 'A'
        fault={'mutant_edit':'edit_site','mutant_decode':'decoder_state'}.get(job,'')
        r=run_one(out,route,fault)
        (out/'SUMMARY.json').write_text(dumps(r)+'\n')
        print(dumps({k:r[k] for k in ('route','fault','accepted','errors','meters')}),flush=True)
        expected=not fault
        if r['accepted']!=expected: raise SystemExit(2)
    print('COMPLETE842',flush=True)

if __name__=='__main__': main()
