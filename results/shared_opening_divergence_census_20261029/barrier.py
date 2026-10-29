#!/usr/bin/env python3
"""Serialized four-group records, independent recomputation and clean rebuild."""
import collections, hashlib, itertools, json, pathlib, shutil
import pilot
O=pathlib.Path(__file__).resolve().parent; G=O/'generated'
def records(q):
 out=[]
 for i,j in itertools.combinations(range(9),2):
  a,b=q['S'][i],q['S'][j];d,r=pilot.direct(a,b); assert (d,r)==pilot.changes(a,b)
  n=min(len(a),len(b)); w={}
  for lag in (32,64):
   stop=min(n,d+lag+1); w[str(lag)]=[[z,x,min(y,stop),lc,rc or y>stop,y>stop] for z,x,y,lc,rc in r if x<stop]
  out.append({'trial':q['trial'],'id':q['id'],'i':i,'j':j,'lengths':[len(a),len(b)],'d':d,'eligible':0<d<n,'runs':r,'windows':w})
 return out
def validate(rows,rs):
 wanted=[]
 for q in rows:wanted.extend(records(q))
 assert len(rs)==len(wanted) and rs==wanted, 'record mismatch'
def build(rows,dest):
 dest.mkdir(exist_ok=True);rs=[]
 for q in rows:rs.extend(records(q))
 (dest/'pairs.jsonl').write_text(''.join(pilot.dumps(x) for x in rs))
 reread=[json.loads(x) for x in (dest/'pairs.jsonl').open()];validate(rows,reread)
 counts=collections.Counter()
 for x in reread:
  counts['pairs']+=1;counts['eligible']+=x['eligible']
  if x['eligible']:
   for z,a,b,l,r in x['runs']:
    counts[('eq' if z else 'ne')+('_censored' if l or r else '_closed')]+=1
 report={'counts':dict(sorted(counts.items())),'scope':'four-group validation pilot only; no main inference'}
 (dest/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 return rs
protocol=json.loads((pilot.P/'MAIN_PROTOCOL.json').read_text()); ids=set(protocol['trials'][:4])
rows=[json.loads(s) for s in (G/'ciphertext.jsonl').open() if json.loads(s)['trial'] in ids]
a=G/'barrier_a';b=G/'barrier_b'
for p in (a,b):
 if p.exists():shutil.rmtree(p)
r=build(rows,a); build(rows,b)
assert all((a/n).read_bytes()==(b/n).read_bytes() for n in ('pairs.jsonl','report.json'))
# Production validator recomputes facts, rather than trusting a newly computed hash.
mutations={}
def reject(name,x):
 try:validate(rows,x)
 except (AssertionError,IndexError,KeyError):mutations[name]=True
 else:raise AssertionError('validator accepted '+name)
reject('missing',r[:-1]);reject('duplicate',r+[r[0]])
for name in ('off_by_one_d','changed_boundary','clipped_run_label','changed_count_rehashed'):
 x=json.loads(json.dumps(r));z=next(v for v in x if v['runs'] and v['windows']['32'])
 if name=='off_by_one_d':z['d']+=1
 elif name=='changed_boundary':z['runs'][0][2]+=1
 elif name=='clipped_run_label':z['windows']['32'][0][5]=not z['windows']['32'][0][5]
 else:
  z['runs'].append(z['runs'][-1]);hashlib.sha256(''.join(pilot.dumps(v) for v in x).encode()).hexdigest()
 reject(name,x)
receipt={'pilot_records':len(r),'mutations_rejected':mutations,'clean_byte_identical':True,'pair_pin':pilot.pin(a/'pairs.jsonl'),'report_pin':pilot.pin(a/'report.json')}
(O/'BARRIER.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print(json.dumps(receipt,indent=2))
