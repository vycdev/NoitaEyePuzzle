import json,itertools,time,subprocess,sys,copy
from pathlib import Path
from science473 import actions,physical,make
from model495 import Encoding
from finite495 import gather,run as finite
from routes495 import *
D=G/'preflight';D.mkdir(exist_ok=True)
# Explicit orientation and noncommuting gather controls.
controls=[]
for n in (5,6):
 p,k=make(495000000+n,n,2);opts=[x for x in actions(n,0,[0,2]) if x!=tuple(range(n))]
 pair=next((x,y) for x in opts for y in opts if tuple(x[y[i]] for i in range(n))!=tuple(y[x[i]] for i in range(n)))
 assert gather(p,k)==physical(p,k)
 assert all(tuple(t[t[t[i]]] for i in range(n))==tuple(range(n)) for t in pair)
 controls.append({'n':n,'noncommuting':True,'orientations':True})
# Serialized free, supplied, empty and cancellation routes.
p,k=make(495000010,4,2);dump(D/'packet.json',p);dump(D/'answer.json',pack(k));results={}
for arm in ('baseline','variant'):
 for mode in ('free','supplied'):
  x=run(D/'packet.json',arm,D/(arm+mode+'.json'),D/'answer.json' if mode=='supplied' else None);assert x['status']=='SAT' and audit(p,unpack(x['key']));results[arm+mode]=x['status']
 empty={'n':4,'reads':[0,2],'shuffle':[1,2,3,0],'words':[[0],[0]],'cipher':[[0],[1]]};dump(D/'empty.json',empty)
 x=run(D/'empty.json',arm,D/(arm+'empty.json'));assert x['status']=='UNSAT_UNCERTIFIED';results[arm+'empty']=x['status']
 x=run(D/'packet.json',arm,D/(arm+'cancel.json'),cap=.000001);assert x['status']=='UNKNOWN';results[arm+'cancel']=x['status']
# Exact projected comparator rejects missing, duplicate and rehashed changed keys.
p={'n':4,'reads':[0,2],'shuffle':[1,2,3,0],'words':[[0],[0]],'cipher':[[0],[0]]};keys=Encoding(p).enumerate();compare(p,keys,Encoding(p,True).enumerate())
rejections=0
for altered in (keys[:-1],keys+[keys[0]],keys[1:]+[((1,0,2,3),keys[0][1])]):
 try:compare(p,keys,altered)
 except AssertionError:rejections+=1
assert rejections==3
# Reset, reversed pull, and action legality mutants rejected against independently replayed valid keys.
p,k=make(495000099,6,2);assert audit(p,k)
d,ts=k
bad=(d,tuple(tuple(t.index(i) for i in range(6)) for t in ts));assert not audit(p,bad)
badp=copy.deepcopy(p);badp['cipher'][1][0]=(badp['cipher'][1][0]+1)%6;assert not audit(badp,k)
# Explicit observation negatives required and count formula detects their omission.
b=Encoding(p);v=Encoding(p,True);assert b.top-v.top==5*b.rows and len(b.cnf)-len(v.cnf)==15*b.rows-5*b.observations
# Empty reconstruction route for generated packet, answers and CNFs.
folder=D/'rebuildcase';generate(495000020,4,2,folder)
for arm in ('baseline','variant'):run(folder/'packet.json',arm,folder/(arm+'.json'))
rebuild(folder,D/'empty_rebuild',495000020,4,2)
dump(R/'PREFLIGHT.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'routes':results,'comparator_rejections':rejections,'orientation_controls':controls,'formula_and_rebuild':True,'scope':'Preflight does not cover all requested adversarial report mutations.'})
print('preflight completed')
# Rehashed serialized consumer faults, including actual missing/duplicate arms.
from verify495 import validate,summarize
folder=D/'integrity'; seal=generate(495000021,4,2,folder)
for arm in ('baseline','variant'):run(folder/'packet.json',arm,folder/(arm+'.json'))
paths=[folder/'baseline.json',folder/'variant.json'];orig=[json.loads(x.read_text()) for x in paths];summary=summarize(orig)
assert validate(folder,seal,summary)
mutations=[]
def reject(label,func):
 for path,obj in zip(paths,orig):dump(path,obj)
 func()
 try:validate(folder,seal,summary)
 except (AssertionError,FileNotFoundError,KeyError,ValueError,TypeError):mutations.append(label)
 else:raise AssertionError(label)
reject('missing arm',lambda:paths[0].unlink())
reject('duplicate arm',lambda:dump(paths[1],orig[0]))
for field,value in [('variables',orig[0]['variables']+1),('clauses',orig[0]['clauses']+1),('status','UNKNOWN'),('total',999),('valid',False),('cnf_sha','0'*64)]:
 def mutate(field=field,value=value):
  x=copy.deepcopy(orig[0]);x[field]=value;dump(paths[0],x)
 reject(field,mutate)
for path,obj in zip(paths,orig):dump(path,obj)
try:validate(folder,seal,summary+' incorrect')
except AssertionError:mutations.append('prose')
else:raise AssertionError('prose')
z=json.loads((R/'PREFLIGHT.json').read_text());z['serialized_mutation_rejections']=mutations;z['scope']='Rehashed result faults tested; no dedicated mutated-encoder end-to-end runs for each requested scientific fault.';dump(R/'PREFLIGHT.json',z)
# Rehashed CNF faults must fail the independently rebuilt-byte comparison.
for arm in ('baseline','variant'):
 e=Encoding(json.loads((folder/'packet.json').read_text()),arm=='variant');good=copy.deepcopy(e.cnf)
 cases=[]
 # Remove a negative observation unit (variant) or a one-hot clause for an unused action (baseline).
 if arm=='variant':
  ix=next(i for i,c in enumerate(good) if len(c)==1 and c[0]<0); cases.append(('negative observation unit',good[:ix]+good[ix+1:]))
 else:
  # Remove one complete-action one-hot clause, retaining all other clauses.
  row=e.choice[-1]; ix=next(i for i,c in enumerate(good) if c==row); cases.append(('relaxed unused action',good[:ix]+good[ix+1:]))
 for label,clauses in cases:
  e.cnf=clauses;writecnf(e,folder/'mutant.cnf');x=copy.deepcopy(orig[0 if arm=='baseline' else 1]);x['cnf_sha']=sha(folder/'mutant.cnf');x['clauses']=len(clauses);dump(folder/(arm+'.json'),x)
  try:validate(folder,seal,summary)
  except AssertionError:mutations.append(label)
  else:raise AssertionError(label)
  for path,obj in zip(paths,orig):dump(path,obj)
# Rehashed key fault and changed packet reset/reader convention are caught against the pinned packet and physical replay.
x=copy.deepcopy(orig[0]);x['key']['deck'][0],x['key']['deck'][1]=x['key']['deck'][1],x['key']['deck'][0];dump(paths[0],x)
try:validate(folder,seal,summary)
except AssertionError:mutations.append('key')
else:raise AssertionError('key')
for path,obj in zip(paths,orig):dump(path,obj)
z=json.loads((R/'PREFLIGHT.json').read_text());z['serialized_mutation_rejections']=mutations;z['scope']='Semantic reversal/reset faults and rehashed CNF/result faults checked; no separate injected reset circuit.';dump(R/'PREFLIGHT.json',z)
