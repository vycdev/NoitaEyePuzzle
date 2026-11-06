"""Class-diverse exhaustive puzzle controls and partial-state soundness stress."""
from ls1101_common import *
from ls1101_calls import call
from ls1101_geometry import input_plan
from ls1101_reduced import layouts,codec
from ls1101_run import native_input,verify
# Read-only pinned definitions, no importing their old common/storage module.
ns=definitions(ROOT/'scripts/lb1097_controls.py',{'oracle','positive_packets'},dict(layouts=layouts,codec=codec,input_plan=input_plan))
oracle=ns['oracle'];positive_packets=ns['positive_packets']

def carriers(p):
 out=[]
 for r,m in layouts():
  for d in itertools.permutations(range(5)):
   pt=codec(d,r,m,cipher=p['cipher'])
   if pt is None:continue
   if any(v>=0 and v!=pt[b][t] for b,row in enumerate(p['crib']) for t,v in enumerate(row)):continue
   flat=sum(pt,[])
   if any(len({flat[q] for q in g})>1 for g in input_plan(p)):continue
   if any(pt[i][:f]!=pt[j][:f] or pt[i][f]==pt[j][f] for i,j,f in p.get('tree',[])):continue
   out.append(dict(read=r,D=list(d),M=m,plaintext=pt))
 return out

def make_packets():
 rng=random.Random(1101001000);packets=[];rows=[]
 for i in range(12):
  r,m=rng.choice(layouts());d=list(range(5));rng.shuffle(d);word=[rng.randrange(2) for _ in range(3)]
  pt=[[rng.randrange(2) for _ in range(2)]+word,[rng.randrange(2) for _ in range(2)]+word]
  p=dict(id=f'diverse{i}',N=5,A=2,K=1,cipher=codec(d,r,m,source=pt),crib=[[-1]*5,[-1]*5],tree=[],passages=[dict(i=0,j=1,start=2,other_start=2,length=3)],solver_seed=1101000000+i,fixed={},cube=dict(origin=r[0],path=[],depth=0))
  p['class_digest']=digest(input_plan(p));cl,n=oracle(p);assert 2<=len(cl)<=20
  ks=carriers(p);assert len(ks)==n and {tuple(sum(k['plaintext'],[])) for k in ks}==cl
  ip=G/'reduced'/f'diverse{i}.json';kp=G/'reduced'/f'diverse{i}.keys.json';write(ip,p);write(kp,ks);packets.append(p)
  rows.append(dict(packet=i,input=pin(ip),carriers=pin(kp),legal_keys_enumerated=10800,compatible_keys=n,class_count=len(cl),class_set_sha256=digest(sorted(cl))))
 write(R/'REDUCED_PACKETS1101.json',dict(seed=1101001000,packets=rows,positive1097_count=4))
 return packets

def enumerate_native(p,name,on):
 actual=set();seals=[]
 for o in range(5):
  q=copy.deepcopy(p);q['cube']=dict(origin=o,path=[],depth=0);q['enumerate_classes']=True;q['support_cut']=on
  z,s=call(q,f'{name}_{"on" if on else "off"}_origin{o}',60)
  assert z['status']=='ENUMERATED',z
  actual.update(tuple(v) for v in z['class_set']);seals.append(s)
 return actual,seals

def reduced():
 packets=make_packets();rows=[]
 for i,p in enumerate(packets+positive_packets()):
  expected,n=oracle(p);on,ss=enumerate_native(p,f'reduced{i}',True);off,tt=enumerate_native(p,f'reduced{i}',False)
  assert on==off==expected,(i,len(on),len(off),len(expected))
  rows.append(dict(packet=i,class_count=len(on),compatible_keys=n,class_set_sha256=digest(sorted(on)),on=ss,off=tt,passed=True))
  clock('stage1_reduced_packet_checkpoint',packet=i,classes=len(on))
 write(R/'REDUCED_CONTROLS1101.json',dict(passed=True,legal_keys_per_packet=10800,class_diverse=12,positive1097=4,rows=rows))
 return packets

def faults():
 rows=[]
 for proof in read(ROOT/'results/latentbank_1097_20261106/FAULT_PREMISES1097.json')['proofs']:
  p=read(ROOT/proof['input']['path']);assert sha(ROOT/proof['input']['path'])==proof['input']['sha256'];e,n=oracle(p);assert not e and n==0
  actual,seals=enumerate_native(p,'fault_'+proof['name'],True);assert not actual
  rows.append(dict(name=proof['name'],premise=proof,calls=seals,passed=True))
 write(R/'FAULT_CONTROLS1101.json',dict(passed=True,rows=rows))

def branch_controls():
 rows=[]
 ps=[read(ROOT/x['input']['path']) for x in read(R/'REDUCED_PACKETS1101.json')['packets']]+positive_packets()
 for i,p in enumerate(ps):
  p['arm']='B';expected,n=oracle(p);actual,seals=enumerate_native(p,f'branchB_reduced{i}',True);assert actual==expected
  rows.append(dict(packet=i,class_count=len(actual),keys=n,calls=seals,passed=True))
 write(R/'BRANCH_CONTROLS1101.json',dict(passed=True,rows=rows))

def full():
 rows=[];plants=read(ROOT/'results/bankfirst_1092_20261106/FRESH_PLANTS1092.json')['plants']
 for i in range(2):
  row=plants[i];p=read(ROOT/row['input']['path']);p['affine_prior']=True;p['cube']=dict(origin=row['true_origin'],path=[],depth=0)
  z,s=call(p,f'fulltext_regression{i}',90);assert z['status']=='SAT',z
  old=read(ROOT/f'generated/bf1092/fulltext/fresh{i}_KL_true.output.json');assert z['key']==old['key'] and z['plaintext']==old['plaintext'];verify(p,z['key'],z['plaintext'])
  rows.append(dict(name=s['name'],passed=True,identical_key_plaintext=True,call=s))
 for i in range(2):
  row=plants[i];p=read(ROOT/f'generated/bf1092/ladder/P4_plant{i}.input.json');truth=read(ROOT/row['answer']['path']);p['fixed']=truth['key']
  z,s=call(p,f'latent_witness{i}',90);assert z['status']=='SAT' and z['plaintext']==truth['source']['pt'];verify(p,z['key'],z['plaintext']);rows.append(dict(name=s['name'],passed=True,call=s))
 write(R/'FULL_CONTROLS1101.json',dict(passed=True,rows=rows))

def main():
 clock('stage1_controls_before')
 try:
  packets=reduced();clock('stage1_reduced_checkpoint',passed=True)
  faults();clock('stage1_fault_checkpoint',passed=True)
  full();clock('stage1_full_checkpoint',passed=True)
 except Exception as e:
  write(R/'CONTROL_FAILURE1101.json',dict(status='FAILED_CONTROL',error=repr(e)));raise
if __name__=='__main__':
 if '--branch-only' in sys.argv:branch_controls()
 else:main()
