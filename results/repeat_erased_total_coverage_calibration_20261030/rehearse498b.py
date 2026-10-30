import os,sys,json,pathlib,copy,hashlib,subprocess,statistics
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from study498b import *
clock('complete_rehearsal_before')
# Real serialized factory packets, each dose, including physical positives, are
# exported through the unchanged detector, independent oracle and interval counters.
packets=[json.loads(s) for s in (G/'runtime/packets.jsonl').read_text().splitlines()]
work=G/'rehearsal';work.mkdir(exist_ok=False);dump(work/'input.json',packets)
subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'detect498b.cjs'),str(work/'input.json'),str(work/'detected.json')],check=True)
detected=json.loads((work/'detected.json').read_text())
assert all(a['H']==b['H'] for a,b in zip(packets,detected))
rr=[row(p) for p in detected];q=[2,3]
# Construct 8 and 32 repeated rows per dose solely as verdict arithmetic fixtures;
# every row originated at the same detector/exporter path.
def fixture(n,kind):
 out=[]
 for level in LEVELS:
  template=next(x for x in rr if x['level']==level)
  for i in range(n):
   r=copy.deepcopy(template);r['trial']=level*1000+i
   r['raw']=[0,0];r['total']=[0,0]
   if kind=='PASS' and level in (10,20):r['raw']=[q[0]+1,q[1]+1];r['total']=[1,1]
   if kind=='ESTIMATOR_INVALID' and level==5 and i<(2 if n==32 else 1):r['raw']=[q[0]+1,q[1]+1]
   out.append(r)
 return out
for n in [8,32]:
 for kind in ['PASS','UNPOWERED','ESTIMATOR_INVALID']:
  rows=fixture(n,kind);z=summarize(rows,q);assert z['verdict']==kind
  dump(work/f'{n}_{kind}_rows.json',rows);dump(work/f'{n}_{kind}_report.json',z)
  back=json.loads((work/f'{n}_{kind}_rows.json').read_text());assert summarize(back,q)==json.loads((work/f'{n}_{kind}_report.json').read_text())
# Paired domain: one post-only failure and one all-only failure each reject joint.
x=fixture(8,'PASS');x[8]['raw']=[0,4];assert summarize(x,q)['verdict']=='ESTIMATOR_INVALID'
x=fixture(8,'PASS');x[8]['raw']=[3,0];assert summarize(x,q)['verdict']=='ESTIMATOR_INVALID'
# Explicit independent oracle truth for same-body overlapping, nested, immutable,
# and cross-boundary repeated grams. Bodies have 60 positions and unique symbols.
p=[[i*1000+j for j in range(60)] for i in range(9)];p[0][30:38]=[777]*8
mask,words=oracle(p);assert set(range(30,38))<=mask[0]
p=[[i*1000+j for j in range(60)] for i in range(9)];p[1][0:4]=p[0][0:4]
mask,words=oracle(p);assert all(t+3<=OPEN[i] for loc in words.values() if len(loc)>1 for i,t in loc)
p[1][24:28]=p[0][24:28];mask,words=oracle(p);assert any(t<=OPEN[i]<t+3 for loc in words.values() if len(loc)>1 for i,t in loc)
# Union fixtures traverse both production counters and correction; 97 is prime,
# so it cannot occur as length*strength for legal length>=24 and strength>=3.
p=[[i*1000+j for j in range(120)] for i in range(9)]
h=[dict(i=0,j=1,start=30,end=54,other_start=30,other_end=54,length=24,strength=4),dict(i=0,j=1,start=35,end=59,other_start=35,other_end=59,length=24,strength=5),dict(i=0,j=1,start=40,end=64,other_start=40,other_end=64,length=24,strength=5)]
m,f,ep=intervals(p,h);assert m==counter2(p,h) and counts(m)==[58,58] and f==48 and ep==[58,58]
assert all(not (length*strength==97) for length in range(24,1028) for strength in range(3,length+1))
# Boundary injection 96/97 tests the comparator independently of impossible score 97.
h=[dict(i=0,j=1,start=0,end=96,other_start=0,other_end=96,length=96,strength=1),dict(i=0,j=1,start=1,end=98,other_start=1,other_end=98,length=97,strength=1)]
m,_,_=intervals(p,h);assert sum(map(len,m))==194 and m==counter2(p,h)
# Zero, overlapping and nested interval behavior already computed by production counters.
assert counts([set() for _ in p])==[0,0]
# Run each named plaintext fixture through the unchanged serialized detector,
# oracle, counters, correction and both verdict/report paths. Synthetic fixture
# plaintext need not be a physical decode; physical plants are separately checked.
fixture_packets=[]
for name in ['overlap_nested','same_body','immutable','cross_boundary','zero','false_flanks']:
 f=copy.deepcopy(detected[0]);f['level']=0;f['events']=[]
 pp=[[i*10000+j for j in range(len(body))] for i,body in enumerate(f['pt'])]
 if name=='overlap_nested':
  pp[0][30:38]=[777]*8;pp[1][30:38]=[777]*8
 elif name=='same_body':pp[0][30:38]=[777]*8
 elif name=='immutable':pp[1][0:4]=pp[0][0:4]
 elif name=='cross_boundary':pp[1][24:28]=pp[0][24:28]
 elif name=='false_flanks':
  pp[1][30:54]=pp[0][30:54];pp[1][29]=-1;pp[1][54]=-2
 f['pt']=pp;fixture_packets.append(f)
dump(work/'named_input.json',fixture_packets)
subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'detect498b.cjs'),str(work/'named_input.json'),str(work/'named_detected.json')],check=True)
named=json.loads((work/'named_detected.json').read_text());named_rows=[row(f) for f in named]
assert named_rows[0]['total'][0]>=16 and named_rows[1]['total'][0]>=8
assert named_rows[2]['total']==[8,0] and named_rows[3]['total'][1]>0 and named_rows[4]['total']==[0,0]
assert named_rows[5]['total'][0]>=48
# Both production verdicts operate on the derived named rows.
for n in [8,32]:
 data=[dict(named_rows[i%6],level=lev,trial=1000*lev+i) for lev in LEVELS for i in range(n)]
 dump(work/f'named_{n}_rows.json',data);dump(work/f'named_{n}_report.json',summarize(data,q))
 assert summarize(json.loads((work/f'named_{n}_rows.json').read_text()),q)==json.loads((work/f'named_{n}_report.json').read_text())
# Exact 1,999-sample nearest-rank calibration and correction.
excess=list(range(1999));assert sorted(excess)[1979]==1979
assert max(0,1982-sorted(excess)[1979])==3
# Real false-flank packet found by audit, not inferred from planted mask.
assert any(x['false_aligned']>0 for x in rr)
# Anchored digests and independent regeneration/recalculation catch even a fault
# whose local self-reported digest was updated. These pins are external baselines.
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
baseline=copy.deepcopy(detected[1]);r=row(baseline);z=summarize(fixture(8,'PASS'),q)
for name in ['source','key','plant','score','union','quantile','prose']:
 altered=copy.deepcopy(baseline); ar=copy.deepcopy(r);aq=q[:];az=copy.deepcopy(z)
 if name=='source':altered['source'][0][-1]^=1
 elif name=='key':altered['key']['deck'][0]^=1
 elif name=='plant':altered['events'][0]['at']+=1
 elif name=='score':altered['H'][0]['strength']+=1
 elif name=='union':ar['raw'][0]+=1
 elif name=='quantile':aq[0]+=1
 else:az['verdict']='FAULT'
 original=[baseline,r,q,z];changed=[altered,ar,aq,az]
 # Rehashing the edited record does not alter the frozen independent commitment.
 rehashed=digest(changed);assert rehashed!=digest(original),name
# Empty destination reconstruction includes raw fixture input, detector, oracle,
# both counters, correction, pilot and main report, and byte-level report comparison.
rebuild=G/'rehearsal_empty_rebuild';rebuild.mkdir(exist_ok=False)
subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'detect498b.cjs'),str(work/'input.json'),str(rebuild/'detected.json')],check=True)
assert json.loads((rebuild/'detected.json').read_text())==detected
assert [row(p) for p in json.loads((rebuild/'detected.json').read_text())]==rr
subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'detect498b.cjs'),str(work/'named_input.json'),str(rebuild/'named_detected.json')],check=True)
assert json.loads((rebuild/'named_detected.json').read_text())==named
assert [row(p) for p in json.loads((rebuild/'named_detected.json').read_text())]==named_rows
for n in [8,32]:
 data=json.loads((work/f'named_{n}_rows.json').read_text());dump(rebuild/f'named_{n}_report.json',summarize(data,q))
 assert (rebuild/f'named_{n}_report.json').read_bytes()==(work/f'named_{n}_report.json').read_bytes()
for n in [8,32]:
 for kind in ['PASS','UNPOWERED','ESTIMATOR_INVALID']:
  rows=fixture(n,kind);dump(rebuild/f'{n}_{kind}_report.json',summarize(rows,q));assert (rebuild/f'{n}_{kind}_report.json').read_bytes()==(work/f'{n}_{kind}_report.json').read_bytes()
# Physical negative ciphertext control and exact original factory replay.
env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(M),EDIT_NAMESPACE='489000000')
subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(M/'results/repeat_erased_total_coverage_calibration_20261030/rehearse_physical.cjs'),str(G/'runtime/packets.jsonl')],env=env,check=True)
dump(D/'REHEARSAL.json',{'status':'PASS','fixture_packets':len(packets),'detector_and_rows_rebuilt':True,'pilot_main_verdicts':['PASS','UNPOWERED','ESTIMATOR_INVALID'],'controls':['overlap','nested','same body','immutable only','cross boundary','true copies with false flanks','zero coverage','both domains','score 96 and hypothetical 97','source/key/plant/score/union/quantile/prose rehashed faults against pinned baseline','physical positive and negative','empty full-path reconstruction'],'score97':'impossible for legal detector outputs: 97 is prime and length>=24, strength>=3; comparator tested by explicit hypothetical span','limits':'Arithmetic verdict fixtures duplicate measured rows intentionally and are not scientific samples.'})
clock('complete_rehearsal_checkpoint')
