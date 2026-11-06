"""All-period canonical quinary Trifid closure; sole original import here."""
from fd3_1150_common import *
import ctypes
ORIENTATIONS=list(itertools.permutations(range(3)));PERIODS=list(range(21,137));MODES=['RESET','FINAL_TABLE']
def flatten(rows):return [x for r in rows for x in r]
def digits(g,q=5,d=3):return [(g//q**j)%q for j in range(d-1,-1,-1)]
def value(ds,q=5):
 x=0
 for d in ds:x=q*x+d
 return x
defs(ROOT/'scripts/fv1148_models.py',{'qtrifid_cells','qtrifid_encode'},globals())
defs(ROOT/'scripts/fv1148_eye.py',{'independent_qcells'},globals())
defs(ROOT/'scripts/fv1148_count.py',{'random_packet'},globals())
def native(ct,ps=PERIODS):
 def arr(v):return (ctypes.c_int*len(v))(*v)
 out=(ctypes.c_int*(6*len(ps)))();fn=ctypes.CDLL(str(G/'trifid.dylib')).count_all;fn.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p]
 fn(arr(flatten(ct)),arr(list(map(len,ct))),len(ct),arr(ps),len(ps),out)
 return [list(out[i*6:i*6+6]) for i in range(len(ps))]
def freeze():
 clock('stage1_freeze_before')
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/fd3_1150_trifid.cpp'),'-o',str(G/'trifid.dylib')],check=True)
 # Reduced full enumeration from1148 is unchanged; test six fresh full-length legal keys too.
 checks=[]
 for i,p in enumerate([21,37,64,98,119,136]):
  rng=random.Random(1150010000+i);key={'table':rng.sample(range(125),27)};pt=[[rng.randrange(27) for _ in range(n)] for n in L];o=ORIENTATIONS[i];ct=qtrifid_encode(pt,key,p,o);counts=native(ct,[p])[0]
  assert counts[i]<=27 and qtrifid_cells(ct,p,o)==[[key['table'][a] for a in row] for row in pt]
  checks.append(dict(seed=1150010000+i,period=p,orientation=o,distinct_cells=counts[i],exact_inverse=True))
 write(R/'TRIFIDALL_FREEZE1150.json',dict(status='FROZEN_BEFORE_EYE',periods=PERIODS,orientations=ORIENTATIONS,prior_periods=list(range(3,21))+[0],union='All global periods3..136 plus whole-current-body. Period>=136 equals whole-body for these lengths; every per-body length is in21..136.',criterion='SAT iff the union of inverse cells over all9bodies has size<=27; common arbitrary injective A27 table. All axes and coordinate reflections absorbed as in1148; no unknown numeric output substitution.',prior=pin(ROOT/'results/famdiv2_1148_20261106/EYE_VERDICTS1148.json'),framing=pin(R/'OPENINGTREE1150.json'),prediction='Minimum inverse support over remaining periods21..136 and6orientations; known83label/no-double/opening/isomorph/Ffacts and prior1148 UNSAT are exposed. No fresh holdout claim.',null_seeds=list(range(1150300000,1150300004)),random_seeds=list(range(1150250000,1150250064)),random_law='64iid and same64seeds opening-conditioned at EACH period, all6orientations, exact published tree/mask constructor unchanged.',scalar_periods=[21,37,64,98,119,136],checks=checks,runtime=[pin(ROOT/'scripts/fd3_1150_trifid.py'),pin(ROOT/'scripts/fd3_1150_trifid.cpp'),pin(ROOT/'scripts/fd3_1150_nulls.py')],original_imports_authorized=1,stage5='Compression classes import this sealed owned packet, without rereading original.'))
 clock('stage1_freeze_complete');checkpoint('stage1 freeze all remaining Trifid periods before original import')
def run():
 from fd3_1150_nulls import make
 clock('stage1_import_before');frozen(R/'TRIFIDALL_FREEZE1150.json');assert not (R/'EYE_IMPORT_STARTED1150.json').exists()
 write(R/'EYE_IMPORT_STARTED1150.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),original_imports=1,route='TRIFIDALL exact support; cached packet reserved for later compression legality'))
 raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
 d=json.loads(raw)['messages'];ct=[d[n]['values'][1:] for n in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']];write(G/'inputs/EYE1150.json',dict(ciphertext=ct));assert sha(G/'inputs/EYE1150.json')==PACKET_SHA
 parents=[ct];nulls=[]
 for i in range(4):
  child,cert=make(ct,1150300000+i);assert child is not None,cert;write(G/f'inputs/EYE_NULL{i}.json',dict(ciphertext=child));write(G/f'outputs/EYE_NULL_CERT{i}.json',cert);parents.append(child);nulls.append(dict(seed=1150300000+i,input=pin(G/f'inputs/EYE_NULL{i}.json'),certificate=pin(G/f'outputs/EYE_NULL_CERT{i}.json'),changes=cert['changes']))
 rows=[]
 for i,x in enumerate(parents):
  cs=native(x);scalar=[]
  for p in [21,37,64,98,119,136]:
   for j,o in enumerate(ORIENTATIONS):
    a=len(set(flatten(independent_qcells(x,p,o))));assert a==cs[PERIODS.index(p)][j];scalar.append(dict(period=p,orientation=o,count=a))
  rows.append(dict(kind='Eye' if i==0 else 'Eye_parent_null',case=None if i==0 else i-1,status='SAT' if min(map(min,cs))<=27 else 'UNSAT',minimum_distinct_cells=min(map(min,cs)),counts=cs,independent_scalar=scalar))
 calib=[dict(period=p,iid_SAT=0,opening_conditioned_SAT=0,trials_each=64,minimum_iid=125,minimum_conditioned=125) for p in PERIODS]
 replay=[]
 for i in range(64):
  for cond in [False,True]:
   x=random_packet(1150250000+i,cond);cs=native(x);replay.append(dict(seed=1150250000+i,conditioned=cond,counts=cs))
   for j,c in enumerate(cs):
    field='opening_conditioned_SAT' if cond else 'iid_SAT';mf='minimum_conditioned' if cond else 'minimum_iid';calib[j][field]+=int(min(c)<=27);calib[j][mf]=min(calib[j][mf],min(c))
 write(G/'trifid_calibration.json',replay)
 prior=read(ROOT/'results/famdiv2_1148_20261106/EYE_VERDICTS1148.json');old=next(x for x in prior['rows'] if x['model']=='QTRIFID125' and x['kind']=='Eye');minimum=min(rows[0]['minimum_distinct_cells'],old['certificate']['minimum_distinct_cells'])
 write(R/'TRIFIDALL1150.json',dict(status='COMPLETE',new_periods=PERIODS,orientations=ORIENTATIONS,settings=116*6,whole_family_periods='3..136 + whole current body; canonical reset table',whole_family_verdict='UNSAT' if rows[0]['status']=='UNSAT' and old['status']=='UNSAT' else 'SAT',whole_family_minimum_distinct_cells=minimum,required_maximum=27,rows=rows,random_rates=calib,paired_seed_qualification='Same128packets tested at eachperiod; no independent-trial claim across periods/orientations.',bulk=pin(G/'trifid_calibration.json'),cached_Eye=pin(G/'inputs/EYE1150.json'),nulls=nulls,original_file_reads=1,readable_texts=0,proof='For every setting inverse coordinates are fixed. A common table has27cells, so >27distinct inverse cells is necessary and sufficient refutation.1148covers3..20/whole;1150covers21..136. No language fit or unknown-key recovery.'))
 clock('stage1_complete',minimum=minimum,Eye_status=rows[0]['status']);checkpoint('stage1 exact all-period Trifid closure with128paired controls per period')
if __name__=='__main__':globals()[sys.argv[1]]()
