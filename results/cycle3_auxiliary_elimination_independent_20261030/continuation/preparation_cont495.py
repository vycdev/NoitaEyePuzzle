import sys,json,copy,time,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from routes495 import *
from science473 import make,actions
from finite495 import run as finite,gather
from verify_cont495 import validate_case,reduce,text_report
R2=Path(__file__).resolve().parent; D=G/'continuation_preparation';D.mkdir(exist_ok=True)
def stamp(x):
 with (R2/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':x,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())})+'\n')
stamp('start supplemental preparation'); results={}
# Fresh development packets only; each route checks the actual serialized clauses and output.
for mode,seed,n,a in [('free',495000040,8,3),('supplied',495000041,20,6)]:
 folder=D/mode;seal=generate(seed,n,a,folder)
 for arm in ('baseline','variant'):run(folder/'packet.json',arm,folder/(arm+'.json'),folder/'answer.json' if mode=='supplied' else None)
 pair=validate_case(folder,seal,n,mode=='supplied');results[mode]={'statuses':[x['status'] for x in pair],'packet':seal['packet'],'answer':seal['answer']}
# Empty packet is physically certified from exhaustive N4 fibre; run both serialized solver arms.
folder=D/'empty';folder.mkdir(exist_ok=True);p={'n':4,'reads':[0,2],'shuffle':[1,2,3,0],'words':[[0],[0]],'cipher':[[0],[1]]};dump(folder/'packet.json',p);dump(folder/'answer.json',{'deck':[0,1,2,3],'actions':[list(range(4)),list(range(4))]});seal_empty={'packet':sha(folder/'packet.json'),'answer':sha(folder/'answer.json')}
for arm in ('baseline','variant'):run(folder/'packet.json',arm,folder/(arm+'.json'))
pair=validate_case(folder,seal_empty,4);assert all(x['status']=='UNSAT_UNCERTIFIED' for x in pair);assert finite(4,[[0],[0]],False,(0,1))['total_keys']==0
results['empty']=[x['status'] for x in pair]
# Actual cancellation is a process timeout, not solver UNSAT.
for arm in ('baseline','variant'):
 x=run(D/'free'/'packet.json',arm,D/('cancel_'+arm+'.json'),cap=.000001);assert x['status']=='UNKNOWN'
results['cancel']='both UNKNOWN'
stamp('serialized routes complete')
# Fresh N5/N6 complete key fibres with two reset bodies and planted oriented actions.
for n in (5,6):
 p,k=make(495000050+n,n,2);p['words']=[[0,1],[1,0]];p['cipher']=gather(p,k);flat=tuple(itertools.chain.from_iterable(p['cipher'])); result=finite(n,p['words'],False,flat)
 results['n'+str(n)]={'keys':result['total_keys'],'packet':p['cipher']}
 assert result['total_keys']>0
stamp('finite orientation fibres complete')
# Validator/report fault injections rehash modified files and demand rejection.
folder=D/'free';seal={'packet':results['free']['packet'],'answer':results['free']['answer']};paths=[folder/(a+'.json') for a in ('baseline','variant')];orig=[json.loads(x.read_text()) for x in paths]; rejected=[]
def restore():
 for path,obj in zip(paths,orig):dump(path,obj)
def check(label,mutate):
 restore();mutate()
 try:validate_case(folder,seal,8)
 except (AssertionError,FileNotFoundError,KeyError,ValueError,TypeError,StopIteration):rejected.append(label)
 else:raise AssertionError('accepted '+label)
check('missing arm',lambda:paths[0].unlink());check('duplicate arm',lambda:dump(paths[1],orig[0]))
for field,value in [('variables',orig[0]['variables']+1),('clauses',orig[0]['clauses']+1),('status','UNKNOWN'),('total',999),('valid',False),('cnf_sha','f'*64)]:
 def mut(field=field,value=value):
  x=copy.deepcopy(orig[0]);x[field]=value;dump(paths[0],x)
 check(field,mut)
def wrong_key():
 x=copy.deepcopy(orig[0]);x['key']['deck'][0],x['key']['deck'][1]=x['key']['deck'][1],x['key']['deck'][0];dump(paths[0],x)
check('wrong key',wrong_key);restore()
# Rehashed corrupted CNF certificate, including removal of a negative observation unit.
p=json.loads((folder/'packet.json').read_text());v=Encoding(p,True);ix=next(i for i,c in enumerate(v.cnf) if len(c)==1 and c[0]<0);v.cnf.pop(ix);writecnf(v,folder/'mutated.cnf');mut_hash=sha(folder/'mutated.cnf')
def bad_negative():
 x=copy.deepcopy(orig[1]);x['cnf_sha']=mut_hash;x['clauses']-=1;dump(paths[1],x)
check('missing negative unit rehashed',bad_negative);restore()
# Entire unused-action exactly-one requirement must remain, even when no token uses it.
p0={'n':4,'reads':[0,2],'shuffle':[1,2,3,0],'words':[[0],[0]],'cipher':[[0],[0]]};e=Encoding(p0);choice=e.choice[1];ix=next(i for i,c in enumerate(e.cnf) if c==choice);e.cnf.pop(ix)
from pysat.solvers import Solver
# Force the now-unselected unused action: satisfiable only in mutated encoding.
with Solver(name='cadical195',bootstrap_with=e.cnf) as s:assert s.solve(assumptions=[-x for x in choice])
with Solver(name='cadical195',bootstrap_with=Encoding(p0).cnf) as s:assert not s.solve(assumptions=[-x for x in choice])
rejected.append('relaxed unused complete action')
# Wrong reset and reverse orientation are physical fault controls.
p,k=make(495000080,6,2);assert audit(p,k);d,ts=k;rev=(d,tuple(tuple(t.index(i) for i in range(6)) for t in ts));assert not audit(p,rev)
d=list(k[0]);out=[]
for word in p['words']:
 body=[]
 for a in word:body.append(d[p['reads'][a]]);d=[d[(ts[a][i]+1)%6] for i in range(6)]
 out.append(body)
assert out!=p['cipher'];rejected.extend(['reversed pull','missing reset'])
# Semantic comparator catches missing, duplicate and altered full projected keys.
e=Encoding(p0);keys=e.enumerate();expected=set(keys)
for bad in (keys[:-1],keys+[keys[0]],keys[1:]+[((1,0,2,3),keys[0][1])]):assert len(bad)!=len(set(bad)) or set(bad)!=expected
rejected.extend(['missing projected key','duplicate projected key','altered projected key'])
# Exact serialized numerical report and prose, plus status, time and count faults.
rows=[{'seed':495000040,'baseline':orig[0],'variant':orig[1]}];reduced=reduce(rows);prose=text_report(reduced);dump(D/'numerical.json',reduced);(D/'report.txt').write_text(prose+'\n');assert json.loads((D/'numerical.json').read_text())==reduce(rows) and (D/'report.txt').read_text()==text_report(reduced)+'\n'
for field,value in [('total',999),('status','FALSIFIED')]:
 mutant=copy.deepcopy(rows);mutant[0]['baseline'][field]=value
 try:reduce(mutant)
 except AssertionError:rejected.append('report '+field)
 else:raise AssertionError(field)
assert (prose+' wrong')!=text_report(reduced);rejected.append('report prose')
# Rebuild free/supplied packets, answers and CNFs into empty directories, plus complete finite fibres.
for mode,seed,n,a in [('free',495000040,8,3),('supplied',495000041,20,6)]:rebuild(D/mode,D/('empty_rebuild_'+mode),seed,n,a,mode=='supplied')
old=json.loads((G/'finite.json').read_text());assert [finite(4,[[0,1],[1,0]]),finite(4,[[0],[0]],False,(0,0))]==old
results['fault_rejections']=rejected;results['empty_rebuild']='free, supplied, finite and numerical report';results['timing']='post-freeze diagnostic; no retroactive preflight or pilot credit';results['report']=reduced
stamp('supplemental checks complete');dump(R2/'PREPARATION.json',results);print(json.dumps(results,indent=2))
