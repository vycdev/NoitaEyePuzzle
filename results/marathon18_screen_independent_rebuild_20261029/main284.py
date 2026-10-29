#!/usr/bin/env python3
"""Frozen serial screen rebuild; stops before delivery reserve on deadline."""
import datetime,hashlib,json,os,sys,time
from pathlib import Path
from pipeline284 import ARMS,write,validate,digest
from audit284 import check
from finalize284 import finalize

root=Path(__file__).resolve().parent; gen=root/'generated';start=time.monotonic();deadline=datetime.datetime.fromisoformat('2026-10-29T22:38:51+00:00')
def clock(label):
 now=datetime.datetime.now(datetime.timezone.utc)
 with (gen/'main_clock.jsonl').open('a') as f:f.write(json.dumps({'stage':label,'utc':now.isoformat(),'seconds':round(time.monotonic()-start,3)})+'\n')
 if now>=deadline:raise TimeoutError('delivery reserve reached')
def pin(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}

def main(src):
 clock('identity start');rows=[json.loads(s) for s in open(src)];assert len(rows)==80
 groups={}
 for q in rows:groups.setdefault(q['trial'],[]).append(q)
 assert len(groups)==16
 assert sum(v[0]['language']=='en' for v in groups.values())==8 and sum(v[0]['language']=='fi' for v in groups.values())==8
 for trial,g in groups.items():
  assert {q['id'] for q in g}==set(ARMS) and len(g)==5 and len({q['source_hash'] for q in g})==len({q['base_key_hash'] for q in g})==len({q['language'] for q in g})==1
  base=next(q for q in g if q['id']=='TB3');b=base['key'].copy();b.pop('id');b.pop('H')
  assert hashlib.sha256(json.dumps(base['pt'],separators=(',',':')).encode()).hexdigest()==base['source_hash']
  assert hashlib.sha256(json.dumps(b,separators=(',',':')).encode()).hexdigest()==base['base_key_hash']
  for q in g:
   assert q['pt']==base['pt'] and all(q['key'][k]==v for k,v in b.items() if not(q['id']=='RA12' and k=='actions'))
   assert list(map(len,q['S']))==[98,102,117,101,136,123,118,119,113]
 clock('identities PASS; writer start')
 out=gen/'main_measurements.jsonl';write(rows,out);clock('writer closed; validator start')
 measured=validate(out,rows);clock('validator PASS; independent audit start')
 lookup={(q['trial'],q['id']):q for q in rows}
 for i,d in enumerate(measured):
  check(lookup[d['trial'],d['id']],d)
  assert d['doubles']==0
  if (i+1)%5==0:clock('independent audited '+str(i+1))
 clock('audit PASS; finalizer start')
 a=finalize(rows,out,gen/'main_final',True);clock('finalizer PASS')
 files=[pin(out),pin(gen/'main_final/aggregate.json'),pin(gen/'main_final/REPORT.md')]
 seal={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'CLOSED','groups':16,'packets':80,'characters':sum(d['characters'] for d in measured),'files':files,'note':'Full physical, independent detector, scalar and graph checks completed before this seal; historical numeric comparison has not been run.'}
 (root/'SCREEN284_SEAL.json').write_text(json.dumps(seal,indent=2)+'\n');clock('seal closed')
 print(json.dumps(seal),flush=True)
if __name__=='__main__':main(sys.argv[1])
