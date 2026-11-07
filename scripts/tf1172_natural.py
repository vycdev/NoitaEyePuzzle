"""Frozen two-case continuous-prose C12 check, with sealed outputs before grading."""
from tf1172_common import *
from tf1172_reference import encrypt,public_charts
from tf1172_sources import tree_check,natural_tree,continuous_candidates
from tf1172_run import control
import copy

def double_counts(ct):return [sum(a==b for a,b in zip(row,row[1:]))for row in ct]
def pattern(row):
 d={};return[d.setdefault(x,len(d))for x in row]
def natural_null(parent,seed):
 rng=random.Random(seed);old=pattern(sum(parent,[]));doubles=double_counts(parent)
 for attempt in range(10000):
  child=copy.deepcopy(parent)
  for b,row in enumerate(parent):
   blocks=[row[p:p+4]for p in range(49,len(row),4)];rng.shuffle(blocks);child[b][49:]=sum(blocks,[])
  changes=sum(a!=b for x,y in zip(parent,child)for a,b in zip(x,y))
  if double_counts(child)!=doubles or changes<30 or pattern(sum(child,[]))==old:continue
  assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(parent,child))
  assert [r[:49]for r in parent]==[r[:49]for r in child]
  return child,dict(seed=seed,attempt=attempt,changes=changes,body_histograms=True,first49_literal=True,per_body_adjacent_equality_counts=doubles,not_common_rename=True,law='Seeded4cell block shuffle after49, preserving all first49 cells, exact per-body histograms, parent adjacent-equality counts, >=30 changes and nonrenaming; at most10000attempts. No truth or solver output conditioning.')
 raise RuntimeError('NATURAL_NULL_SOURCE_CAP10000')

def main():
 clock('stage1_natural_before')
 assert read(R/'REGRADE1169.json')['status']=='AGREES'
 write(R/'NATURAL_FREEZE1172.json',dict(plants=[1172100000,1172100001],nulls=[1172150000,1172150001],model='TOFFOLI19/A27/19 phases/unknown shared S83 naming',decoder='Unchanged1169 named solver logic, owned storage imports only',cap=600,raised_control_cap=900,rung='C12',horizons=True,success='>=1007/1027 and every residual certified by legal exact full-packet reencryption',source='Whole continuous public prose windows selected for the exact full36-pair opening tree from all8reserved books. No4character joins, character edits, or imposed copied cores. Additional1169 source mask/flatness/copy conditions are not silently asserted.',sealing='All4outputs sealed before answers loaded for grade; single executor procedural separation, not OS/human blindness.',source_code=pin(ROOT/'scripts/tf1172_sources.py'),runner_code=pin(ROOT/'scripts/tf1172_named.py')))
 books=read(R/'SOURCES1172.json')['books'];rows=continuous_candidates(books);packets=[]
 for i in range(2):
  seed=1172100000+i;bodies,provenance,stats=natural_tree(rows,seed);pt=[[ABC.index(c)for c in row]for row in bodies];rng=random.Random(seed);key=[[rng.randrange(64),rng.randrange(83)]for _ in range(19)];sigma=list(range(83));random.Random(seed^0x11690000).shuffle(sigma);ct=encrypt(pt,key,sigma,public_charts());assert tree_check(ct,25)
  answer=G/'answers'/f'natural{i}.json';write(answer,dict(seed=seed,plaintext=pt,key=key,sigma=sigma,ciphertext=ct,provenance=provenance,source_stats=stats));crib=[row[:12]for row in pt];null,certificate=natural_null(ct,1172150000+i)
  write(G/'inputs'/f'natural{i}_null_source.json',dict(ct=null,certificate=certificate))
  packets.append(dict(case=i,seed=seed,answer=pin(answer),input=pin(G/'inputs'/f'natural{i}_null_source.json'),plant=dict(name='TOFFOLI19',ct=ct,crib=crib,horizons=True),null=dict(name='TOFFOLI19',ct=null,crib=crib,horizons=True),source_stats=stats,adjacent_equality_counts=double_counts(ct)))
 write(R/'NATURAL_INPUT_SEAL1172.json',dict(packets=[{k:v for k,v in x.items()if k not in ('plant','null')}for x in packets]))
 del rows
 outputs=[]
 for p in packets:
  for kind in ['plant','null']:
   tag=f'natural{p["case"]}_{kind}';result=control(p[kind],tag,600,900);path=G/'outputs'/f'{tag}.json'
   outputs.append(dict(case=p['case'],kind=kind,status=result['status'],primary_status=result.get('primary_status',result['status']),output=pin(path),effective_output=result['effective_output']))
   write(R/'NATURAL_OUTPUT_PROGRESS1172.json',dict(rows=outputs))
 write(R/'NATURAL_OUTPUT_SEAL1172.json',dict(rows=outputs,utc=dt.datetime.now(dt.timezone.utc).isoformat(),all_outputs_sealed_before_grade=True))
 graded=[]
 for row in outputs:
  p=packets[row['case']];out=read(ROOT/row['effective_output']['path']);g=dict(row)
  if out['status']=='SAT':
   ans=read(ROOT/p['answer']['path']);target=p[row['kind']]['ct'];assert encrypt(out['plaintext'],out['key'],out['sigma'],public_charts())==target,'FAILED_CONTROL_REENCRYPTION'
   if row['kind']=='plant':
    residual=[(b,t,a,c)for b,(x,y)in enumerate(zip(ans['plaintext'],out['plaintext']))for t,(a,c)in enumerate(zip(x,y))if a!=c];g.update(correct=1027-len(residual),total=1027,success=1027-len(residual)>=1007 and row.get('primary_status',row['status'])=='SAT',residuals=len(residual),joint_equivalence_certificate=True,exact_reencryption=True)
   else:g.update(exact_reencryption=True,text=[''.join(ABC[a]for a in body)for body in out['plaintext']])
  elif row['kind']=='plant':g.update(correct=0,success=False)
  graded.append(g)
 successes=sum(z.get('success',False)for z in graded);nulls=[z['status']for z in graded if z['kind']=='null']
 write(R/'NATURAL_C12.json',dict(successes=successes,total=2,rows=graded,nulls=nulls,label='CONDITIONAL_ON_SOURCE'if successes==0 else 'NATURAL_SOURCE_CHECK',new_owner_gate_credit=0,reason='Two-case realism diagnostic, not a fresh4case gate. Eye authorization rests on regraded1169C12gate plus a literal frozen menu.'))
 clock('stage1_natural_complete',successes=successes,nulls=nulls)
if __name__=='__main__':main()
