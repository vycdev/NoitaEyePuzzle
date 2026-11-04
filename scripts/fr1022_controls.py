"""Complete answer-set controls before pricing. Failed variants are dropped."""
from fr1022_common import *
from fr1022_physical import encrypt,decode
from fr1022_oracle import oracle,sig

def verify(hs,ip,A):
 z=list(map(float,Path(ip).read_text().split()));N,A,B=int(z[0]),int(z[1]),int(z[2]);ix=10
 for _ in range(4):n=int(z[ix]);ix+=1+n
 ix+=N;ct=[];crib=[]
 for b in range(B):n,c=map(int,z[ix:ix+2]);ix+=2;ct.append(list(map(int,z[ix:ix+n])));ix+=n;crib.append(list(map(int,z[ix:ix+c])));ix+=c
 if N==83:
  for h in hs:
   assert encrypt('M61_A4',h['w'],h['q'],h['text'],A)==ct
   assert decode('M61_A4',h['w'],h['q'],ct,A)==h['text']
   assert all(a<0 or h['text'][b][t]==a for b,row in enumerate(crib)for t,a in enumerate(row))
 return ct,crib

def main():
 clock('stage1_controls_start');table=G/'tables/reduced_A4.actions';shutil.copy2(OG/'tables/reduced_A4.actions',table);baselines={};inputs=[];tiny=[]
 # The independent oracle reconstructs the four action rows from the tiny table.
 buf=table.read_bytes();actions={(u,v,0,0):[list(buf[((u*2+v)*2+a)*6:((u*2+v)*2+a+1)*6])for a in range(2)]for u in range(2)for v in range(2)}
 for i in range(12):
  name=f'REL_TINY_{i:02}';ip=G/'inputs'/f'C_{name}.in';shutil.copy2(OG/'inputs'/f'{name}.in',ip)
  s,hs=execute(f'C_BASE_{name}',ip,A=2,table=table);ct,crib=verify(hs,ip,2);truth=oracle(ct,crib,actions);assert s['exhaustive']and{sig(h)for h in hs}==truth
  tiny.append(dict(i=i,keys=len(truth),set_sha256=digest(sorted(truth))));baselines[name]=hs;inputs.append((name,ip,2,table))
 rows=read(OG/'GATE_A27_rows.json');truths=[s for s in rows if s['hits']];negs=random.Random(1022000001).sample([s for s in rows if not s['hits']],20)
 for row in truths+negs:
  name=row['name'];ip=G/'inputs'/f'C_{name}.in';shutil.copy2(OG/'inputs'/f'{name}.in',ip);s,hs=execute(f'C_BASE_{name}',ip,A=27);assert nonclock(records(OG/'outputs'/f'{name}.jsonl'))==nonclock(records(G/'outputs'/f'C_BASE_{name}.jsonl'))
  verify(hs,ip,27);baselines[name]=hs;inputs.append((name,ip,27,None))
 verdicts=[]
 for v in ['R','J','RJ']:
  checks=[];faults=[];failed=None
  try:
   for name,ip,A,tab in inputs:
    s,hs=execute(f'C_{v}_{name}',ip,variant=v,A=A,table=tab);verify(hs,ip,A)
    assert s['exhaustive']and hs==baselines[name],(name,'complete witnesses differ or cap')
    checks.append(dict(name=name,witnesses=len(hs),exact_records=True,nodes=s['nodes'],seconds=s['seconds']))
   # Three actual answer-changing faults, including deliberate unsound pruning.
   for fault in [1,2,4]:
    caught=None
    for name,ip,A,tab in inputs[:12]:
     z=ip.read_text().split();z[7]=str(fault);fp=G/'inputs'/f'C_{v}_FAULT{fault}_{name}.in';fp.write_text(' '.join(z)+'\n')
     s,hs=execute(f'C_{v}_FAULT{fault}_{name}',fp,variant=v,A=A,table=tab)
     if {sig(h)for h in hs}!={sig(h)for h in baselines[name]}:caught=name;break
    assert caught is not None,('fault not caught',fault)
    faults.append(dict(fault=fault,caught=True,case=caught,meaning={1:'wrong reset',2:'copied instead of transported reader',4:'unsound prune drops all subtree completions'}[fault]))
  except Exception as e:failed=repr(e)
  verdicts.append(dict(variant=v,passed=failed is None,failed=failed,checks=checks,faults=faults,complete_sets=sum(s['name'].startswith('REL_TINY')for s in checks),english_truths=sum(s['name']in{x['name']for x in truths}for s in checks),english_negatives=sum(s['name']in{x['name']for x in negs}for s in checks)))
  write(R/'CONTROLS1022.json',dict(variants=verdicts,tiny_oracles=tiny,surviving=[x['variant']for x in verdicts if x['passed']],no_post_exposure_repair=True));clock('stage1_variant_done',variant=v,passed=failed is None)
 clock('stage1_controls_done',surviving=[x['variant']for x in verdicts if x['passed']])
if __name__=='__main__':main()
