#!/Users/vycdev/eyeloop/venv/bin/python
import itertools,json,hashlib,time,sys,random,pathlib,os
from audit import Builder,actions,direct,inverse,allkeys,dump,P,G
ROOT=P.parent/'cycle3_sparse_trajectory_factorization_20261030'
ROOT=pathlib.Path(os.environ['AUDIT_PRODUCER'])
N=4; A=2; WORDS=[[0,1],[1,0]]
def now():
 from datetime import datetime,timezone
 return datetime.now(timezone.utc).isoformat()
def clock(stage):
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'utc':now(),'stage':stage},sort_keys=True)+'\n')
def read(p):return json.loads(p.read_text())
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def timed(fn):
 t=time.monotonic();v=fn();return v,time.monotonic()-t
def makekeys():
 keys=allkeys(N,A);f={x:set() for x in itertools.product(range(N),repeat=4)}
 for d,a in keys:
  z=direct(N,WORDS,d,a);assert z==inverse(N,WORDS,d,a);f[tuple(sum(z,[]))].add((d,a))
 return keys,f
def projected(packet,truth):
 cipher=[list(packet[:2]),list(packet[2:])]; results=[];ts={'build':0.,'enumeration':0.,'serialize':0.,'parse':0.,'rebuild':0.}
 for sparse in (False,True):
  b,t=timed(lambda:Builder(N,A,WORDS,cipher,sparse));ts['build']+=t
  found,t=timed(b.enumerate);ts['enumeration']+=t;assert found==truth
  p=G/'pilot.cnf'
  def write():
   with p.open('w') as f:
    f.write(f'p cnf {len(b.rev)-1} {len(b.cl)}\n')
    for c in b.cl:f.write(' '.join(map(str,c))+' 0\n')
  _,t=timed(write);ts['serialize']+=t
  def parse():
   with p.open() as f:
    head=f.readline().split();assert head==['p','cnf',str(len(b.rev)-1),str(len(b.cl))]
    c=[tuple(map(int,line.split())) for line in f];assert len(c)==len(b.cl) and all(z[-1]==0 for z in c)
    assert [z[:-1] for z in c]==b.cl
  _,t=timed(parse);ts['parse']+=t
  b2,t=timed(lambda:Builder(N,A,WORDS,cipher,sparse));ts['rebuild']+=t
  assert b2.cl==b.cl and b2.names==b.names
  for d,a in found:assert b.verify(b.extend(d,a))
  results.append(found)
 return results,ts
def certificate_sample():
 # Measures verification and complete serialization/parsing only; never launches an N20 solver.
 row=next(x for x in read(ROOT/'TIMING_RECEIPTS.json')['rows'] if x['seed']==485100000 and x['arm']=='baseline');key=row['output']['key'];rng=random.Random(row['seed']);n=20;A=6
 rng.sample(range(n),n)
 for a in range(A):rng.choice(actions(n,a,A))
 prefix=[i%A for i in range(8)];shared=[rng.randrange(A) for _ in range(8)];words=[(prefix+shared)[:z]+[rng.randrange(A) for _ in range(length-z)] for length,z in ((40,16),(48,16),(56,8))]
 cipher=direct(n,words,key['deck'],key['actions']);assert cipher==inverse(n,words,key['deck'],key['actions'])
 times={}
 b,t=timed(lambda:Builder(n,A,words,cipher,False));times['build']=t
 m,t=timed(lambda:b.extend(key['deck'],key['actions']));times['extend']=t
 _,t=timed(lambda: b.verify(m) or (_ for _ in ()).throw(AssertionError()));times['verify']=t
 p=G/'sample.cnf'
 def write():
  with p.open('w') as f:
   f.write(f'p cnf {len(b.rev)-1} {len(b.cl)}\n')
   for c in b.cl:f.write(' '.join(map(str,c))+' 0\n')
 _,t=timed(write);times['serialize']=t
 def parse():
  with p.open() as f:
   assert f.readline().split()==['p','cnf',str(len(b.rev)-1),str(len(b.cl))];count=0
   for line in f:
    c=list(map(int,line.split()));assert c[-1]==0 and any((v>0)==(abs(v) in m) for v in c[:-1]);count+=1
   assert count==len(b.cl)
 _,t=timed(parse);times['parse']=t
 b2,t=timed(lambda:Builder(n,A,words,cipher,False));times['rebuild']=t
 assert b2.cl==b.cl and b2.names==b.names
 return times
def freeze():
 clock('before pre-pilot freeze');assert read(P/'CONTROLS.json')['real_conflict_cap']=='UNKNOWN'
 files=['audit.py','producer_numbering.py','controls.py','certificates.py','reconstruct.py','compare.py','rebuild_check.py','DERIVATION.md','run.py','CONTROLS.json']
 doc={'frozen_utc':now(),'sha256':{x:h(P/x) for x in files},'scope':'synthetic only; complete key fibres; no Eye or evaluator answers','physical_model':'readers 2a; emit then Dnew[p]=Dold[(T(p)+1) mod N]; universal no-double; common reset; identity or oriented 3-cycle', 'pilot':'lexicographic first 16 N4 packets, bodies [0,1],[1,0]; no replacement; plus unused fixture','census':'all 256 packets; block complete physical deck and actions; seal before comparing producer barrier','certificates':'8 fixed input packet seeds 485100000..007, both sealed SAT witnesses, complete physical and signed assignment audits, producer-compatible and independently numbered builders','limits':'one worker, numerical pools one; 10800 awake seconds; 1200 seconds delivery reserve; no N20 solving or timing trials','success':'all oracle/formula projected sets equal; all hashes, clauses and physical checks pass; empty reconstruction agrees','caps':'UNKNOWN is not UNSAT; stop on proof/correctness discrepancy or infeasible forecast'}
 dump(P/'FREEZE.json',doc);clock('pre-pilot freeze checkpoint')
def verify_freeze():
 f=read(P/'FREEZE.json');assert all(h(P/x)==v for x,v in f['sha256'].items())
def pilot():
 verify_freeze();clock('before pilot');keys,f=makekeys();tot={x:0. for x in ('build','enumeration','serialize','parse','rebuild')};rows=[]
 for packet in list(f)[:16]:
  sets,t=projected(packet,f[packet]);rows.append({'packet':packet,'count':len(sets[0])});
  for k in tot:tot[k]+=t[k]
 unused={(d,a) for d,a in keys if direct(4,[[0]],d,a)==[[0]]}
 for sparse in (False,True):assert Builder(4,2,[[0]],[[0]],sparse).enumerate()==unused
 sample=certificate_sample();elapsed=(time.time()-START_UTC)
 # Budget both the census and its fresh empty rebuild, plus certificate verification and fresh rebuild.
 # Sample uses baseline, the larger CNF; factor two covers producer-compatible plus owned numbering.
 forecast=elapsed+2*sum(tot.values())*16+2*16*2*sum(sample.values())+1200
 out={'rows':rows,'unused_fixture_count':len(unused),'N4_seconds_by_stage':tot,'certificate_sample_seconds_by_stage':sample,'elapsed_utc_seconds':elapsed,'forecast_seconds_from_start':forecast,'reserve_seconds':1200,'decision':'PASS' if forecast<10800 else 'STOP','forecast_method':'twice extrapolated N4 full census; 16 checks times two numbering conventions and twice for empty rebuild; 1200 delivery reserve'}
 dump(P/'PILOT_FROZEN.json',out);assert out['decision']=='PASS';clock('pilot checkpoint')
def census():
 verify_freeze();assert read(P/'PILOT_FROZEN.json')['decision']=='PASS';clock('before full census');keys,f=makekeys();rows={};start=time.monotonic()
 for packet,truth in f.items():
  sets,t=projected(packet,truth);serialized=sorted([[list(d),[list(a) for a in acts]] for d,acts in sets[0]]);rows[','.join(map(str,packet))]={'count':len(serialized),'sha256':hashlib.sha256(json.dumps(serialized,separators=(',',':')).encode()).hexdigest()}
 unused={(d,a) for d,a in keys if direct(4,[[0]],d,a)==[[0]]}
 for sparse in (False,True):assert Builder(4,2,[[0]],[[0]],sparse).enumerate()==unused
 counts=[x['count'] for x in rows.values()];out={'fibres':rows,'legal_keys':len(keys),'nonempty':sum(x>0 for x in counts),'empty':sum(x==0 for x in counts),'sum':sum(counts),'unused_component':len(unused),'seconds':time.monotonic()-start}
 dump(P/'CENSUS_SEAL.json',out);clock('full key-set census sealed')
 # Post-seal comparisons only.
 barrier=read(ROOT/'BARRIER.json');old=read(P.parent/'CENSUS_SEAL.json');assert all(out[k]==old[k] for k in ('fibres','legal_keys','nonempty','empty','sum'))
 assert (out['legal_keys'],out['nonempty'],out['empty'],out['sum'])==(barrier['legal_keys'],barrier['nonempty_fibres'],barrier['empty_fibres'],barrier['complete_projected_key_totals']['baseline'])
 dump(P/'CENSUS_COMPARISON.json',{'producer_barrier':'matches','earlier_independent_fibre_hashes':'all 256 match','unused_150':len(unused),'sealed_sha256':h(P/'CENSUS_SEAL.json')});clock('census comparison checkpoint')
START_UTC=1793339453 # 2026-10-30T05:50:53Z, conservative UTC elapsed; Mac never sleeps.
if __name__=='__main__':
 {'freeze':freeze,'pilot':pilot,'census':census}[sys.argv[1]]()
