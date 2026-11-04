import sys;sys.dont_write_bytecode=True
from cl1031_calls import *
from concurrent.futures import ThreadPoolExecutor

def controls():
 clock('stage1_controls_start');reduced=[];faults=[];truths=[]
 ns={};src=(ROOT/'scripts/cl1030_naming.py').read_text();exec(src[src.index('def brute_keys('):src.index('\ndef controls(')],globals(),ns);brute_keys=ns['brute_keys']
 for i in range(12):
  p=historical(OG/'inputs'/f'tiny{i}.in');p.update(cap=2,limit=500000,mode=1)
  expected=brute_keys(p['ct'],p['cr'],p['n'],p['a'],p['dom']);hs,s=call(f'control_tiny{i}',p,5,1031100000+i,False)
  assert s['exhaustive']and keyset(hs)==expected,('COMPLETE_SET_MISMATCH',i,len(hs),len(expected))
  reduced.append(dict(case=i,keys=len(expected),set_sha256=hashlib.sha256(repr(sorted(expected)).encode()).hexdigest(),summary=s))
  if not faults and expected:
   w,q,text=sorted(expected)[0];target=0
   for v in w:target=target*p['base']+v
   # Freeze sensitive finite witness chosen by exhaustive physical brute force.
   fp=dict(p,dom=[[v]for v in w],q=list(q),cr=[list(x)for x in text],limit=1,cap=.05,skip=target,mode=0)
   good,gs=call('fault_reference',fp,4,1031110000,False);assert good
   for fault,label in [(7,'dropped_root'),(8,'root_starved_of_slices'),(3,'wrong_action_table')]:
    bad,bs=call('sensitive_fault'+str(fault),dict(fp,fault=fault),4,1031110000,False);assert not bad,(label,'NOT_SENSITIVE')
    faults.append(dict(label=label,caught=True,brute_case=i,selected_keyword=target,summary=bs))
 for i in range(4):
  p=historical(H981/f'inputs/whole{i}.in');p.update(cap=30);ans=read(H981/f'answers/whole{i}.json');hs,s=call(f'exposed_truth{i}',p,4,1031120000+i)
  assert len(hs)==1 and hs[0]['w']==ans['w']and hs[0]['q']==ans['q'];truths.append(s)
 # One-root reduction is compared against unmodified1030ANNEAL with same input/seed.
 p=read(OG/'dev0_packet.json');p.update(cap=30);hs,s=call('singleton_equivalence',p,4,1031130000)
 ip=Path(s['input']['path']);op=G/'outputs/singleton_reference1030.jsonl'
 with ip.open()as fi,op.open('w')as fo:subprocess.run([str(ROOT/'results/cl_census_anneal_1030_20261104/generated/anneal_engine'),'2',str(H13/'generated/models/A27_order5.bin'),'1031130000'],stdin=fi,stdout=fo,check=True)
 ref=[json.loads(v)for v in op.read_text().splitlines()];assert keyset(hs)==keyset(ref[:-1])and s['anneal_evaluations']==ref[-1]['anneal_evaluations']
 write(R/'CONTROLS1031.json',dict(status='PASS',reduced=reduced,truths=truths,faults=faults,one_root_reduction=dict(summary=s,reference=pin(op),same_witness_and_evaluations=True),no_eye_contact=True))
 clock('stage1_controls_complete',complete_sets=12,truths=4,faults=3)

def prepare():
 clock('stage1_freeze');assert read(R/'CONTROLS1031.json')['status']=='PASS';calls=[]
 for i in range(6):
  p,answer=exposed(i);p.update(cap=300);write(G/f'stage1_{i}_packet.json',p);calls.append(dict(name=f'stage1_{i}',plant=i,seed=1031200000+i,packet=pin(G/f'stage1_{i}_packet.json'),answer=str(answer)))
 write(R/'STAGE1_PROTOCOL1031.json',dict(status='FROZEN_BEFORE_SOLVING',build=pin(R/'PORTFOLIO_BUILD1031.json'),binary=pin(G/'portfolio'),calls=calls,cap=300,domain=531441,shape=SHAPE,required='1030plant0must recover>=98%with proven equivalence, else stop; no retuning after exposure',owner_gate_credit=False))

def run():
 clock('stage1_exposed_start');f=read(R/'STAGE1_PROTOCOL1031.json');assert sha(G/'portfolio')==f['binary']['sha256']
 def work(c):
  hs,s=call(c['name'],read(c['packet']['path']),4,c['seed']);print(c['name'],s['status'],s['survivor_count'],s['seconds'],flush=True);return dict(**c,summary=s)
 with ThreadPoolExecutor(max_workers=2)as pool:rows=list(pool.map(work,f['calls']))
 write(R/'STAGE1_OUTPUT_SEAL1031.json',dict(before_grading=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),outputs=[r['summary']['output']for r in rows]))
 grades=[grade(c)for c in rows];passed=grades[0]['passed'];write(R/'STAGE1_1031.json',dict(status='PASS'if passed else'FAIL_STOP_PLANT0',passed=sum(r['passed']for r in grades),grades=grades,no_retuning=True))
 clock('stage1_complete',passed=sum(r['passed']for r in grades),plant0=passed)
if __name__=='__main__':{'controls':controls,'prepare':prepare,'run':run}[sys.argv[1]]()
