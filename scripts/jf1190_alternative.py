"""C12-preserving alternative search on one exposed plant per selected clock."""
from jf1190_stage2 import *
from jf1190_harness import child

def main():
 if not(R/'SECOND_CACHE_REPLAY1190.json').exists():subprocess.run([PY,'scripts/jf1190_pair_replay.py'],check=True)
 clock('identifiability_search_start');old=read(R/'IDENTIFIABILITY1190.json');names=read(R/'SELECTION1190.json')['selected'];rows=[];jobs=[];aa=[]
 for name in names:
  existing=[x for x in old['alternatives']if x['name']==name]
  if existing:rows.append(dict(name=name,status='ALREADY_CERTIFIED',existing=existing));continue
  p=read(R/'DEV_INPUT_SEAL1190.json')['packets'][name][0];a=read(ROOT/p['answer']['path']);s=spec(a,'C12')|dict(reference=a['plaintext'],min_differences=21,supplied=a['key']);jobs.append((s,300,'explicit_alternative_'+name));aa.append((name,a))
 if jobs:
  m=child(['clang++','-std=c++17','-O3','-DNDEBUG','scripts/jf1190_solver.cpp','-o',G/'jf1190_solver_alt'],90,'alternative_build',native=True);assert m['reason']=='EXIT';outs=batch(jobs,'EXPLICIT_ALTERNATIVE_SEAL1190.json')
  for(name,a),o in zip(aa,outs):
   check(o,a['config'],a['ciphertext']);rec=dict(status='UNKNOWN_CAPPED'if o['status']=='CAPPED'else'UNIDENTIFIABLE'if o['status']=='SAT'else'NO_ALTERNATIVE_IN_SUPPLIED_AF_SUBFAMILY',name=name,cap=300,output=o.get('output'),minimum_requested_differences=21,scope='Positive witness proves full-model ambiguity. True AF coordinates supplied only to accelerate this existence search; naming and context table hidden. Failure or UNSAT in this subfamily does not establish full-model identifiability.')
   if o['status']=='SAT':
    n=sum(x!=y for row,rr in zip(o['plaintext'],a['plaintext'])for x,y in zip(row,rr));assert n>=21;assert all(row[:12]==rr[:12]for row,rr in zip(o['plaintext'],a['plaintext']));rec.update(differences=n,C12_preserved=True,exact_joint_reencryption=True)
   rows.append(rec)
 write(R/'EXPLICIT_ALTERNATIVE1190.json',dict(rows=rows));clock('identifiability_search_complete')
if __name__=='__main__':main()
