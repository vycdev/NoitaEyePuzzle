"""Frozen pilot, independent census, sealed output, and empty-storage reconstruction."""
import datetime as dt, time, json, hashlib, sys
from pathlib import Path
from model521 import IDS,build
from engine521 import compute
from consumer521 import dumps,summary,prose,verify
from precheck521 import sources

ROOT=Path(__file__).resolve().parent; GEN=ROOT/'generated'; DEADLINE=dt.datetime.fromisoformat('2026-10-30T08:39:26+00:00')
def clock(stage,**extra):
    now=dt.datetime.now(dt.timezone.utc); row={'stage':stage,'utc':now.isoformat(),**extra}
    with (GEN/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    if now>=DEADLINE: raise TimeoutError('1200-second delivery reserve reached')
def save(path,obj): path.write_text(dumps(obj))
def pin(p):
    b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def snapshot():
    books=sources(); acts={}
    for name in IDS:
        for A in (27,30):
            u,r=build(name,A); acts[f'{name}:{A}']={'actions':u.tolist(),'readers':r.tolist()}
    return {'books':books,'actions':acts}
def calculate(u,r,b): return compute(u,r,b['counts'],b['histogram']),compute(u,r,b['counts'],b['histogram'],8,True)
def pilot():
    clock('pilot_start'); snap=snapshot(); outcomes=[]
    for name,book in [('COR30',1400),('COR30',11940),('D41',1400)]:
        b=next(b for b in snap['books'] if b['book']==book);u,r=build(name,len(b['counts']))
        t=time.monotonic();f=compute(u,r,b['counts'],b['histogram']);ft=time.monotonic()-t
        t=time.monotonic();e=compute(u,r,b['counts'],b['histogram'],8,True);et=time.monotonic()-t
        err=max(abs(x-float(y)) for x,y in zip(f,e));assert err<1e-11
        outcomes.append({'arm':name,'book':book,'float_seconds':ft,'exact_seconds':et,'max_error':err})
    estimate=2*108*(max(o['float_seconds']+o['exact_seconds'] for o in outcomes))+600
    remain=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
    out={'status':'PASS' if estimate<remain else 'TIME_LIMIT','cases':outcomes,'forecast_seconds_two_censuses_and_comparison':estimate,'remaining_seconds_before_delivery_reserve':remain}
    save(ROOT/'PILOT.json',out);clock('pilot_checkpoint',**out)
    if out['status']!='PASS':raise TimeoutError('forecast exceeds research time')
def census():
    clock('census_start');snap=snapshot();save(GEN/'snapshot.json',snap); curves={};exact={}
    for name in IDS:
        for b in snap['books']:
            key=f'{name}:{b["book"]}';u,r=build(name,len(b['counts']))
            f,e=calculate(u,r,b);curves[key]=f;exact[key]=[str(x) for x in e]
            assert max(abs(x-float(y)) for x,y in zip(f,e))<1e-11
            clock('completed_curve',arm=name,book=b['book'])
    rows=summary(curves,snap['books']);erows=summary(exact,snap['books'],True);txt=prose(rows)
    save(GEN/'curves.json',curves);save(GEN/'exact.json',exact);save(ROOT/'SUMMARY.json',rows);save(ROOT/'EXACT_SUMMARY.json',erows);(ROOT/'NUMERICAL_PROSE.txt').write_text(txt)
    seal={str(p.relative_to(ROOT)):pin(p) for p in [GEN/'snapshot.json',GEN/'curves.json',GEN/'exact.json',ROOT/'SUMMARY.json',ROOT/'EXACT_SUMMARY.json',ROOT/'NUMERICAL_PROSE.txt']}
    save(ROOT/'INDEPENDENT_SEAL.json',{'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'files':seal})
    clock('census_sealed',curves=len(curves),exact_values=sum(map(len,exact.values())))
def reconstruct():
    clock('reconstruction_start');snap=json.loads((GEN/'snapshot.json').read_text());curves=json.loads((GEN/'curves.json').read_text());exact=json.loads((GEN/'exact.json').read_text());rows=json.loads((ROOT/'SUMMARY.json').read_text());erows=json.loads((ROOT/'EXACT_SUMMARY.json').read_text());txt=(ROOT/'NUMERICAL_PROSE.txt').read_text()
    verify(snap,curves,exact,rows,erows,txt,calculate,sources)
    save(ROOT/'RECONSTRUCTION.json',{'status':'PASS','utc':dt.datetime.now(dt.timezone.utc).isoformat(),'curves':len(curves),'exact_values':sum(map(len,exact.values()))})
    clock('reconstruction_checkpoint')
if __name__=='__main__':
    {'pilot':pilot,'census':census,'reconstruct':reconstruct}[sys.argv[1]]()
