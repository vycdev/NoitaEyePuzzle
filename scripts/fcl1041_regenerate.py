"""Deterministic replay of1041synthetic inputs; never reruns a solver."""
import sys;sys.dont_write_bytecode=True
from fcl1041_common import *
from fcl1041_decoder import source
from fcl1041_nulls import null

def main():
 clock('closeout_seed_replay_start');rows=[];dst=G/'seed_replay';dst.mkdir(exist_ok=True)
 for kind in ('PILOT','GATE'):
  seal=R/f'{kind}_INPUT_SEAL1041.json'
  if not seal.exists():continue
  for c in read(seal)['calls']:
   if c['kind']!='positive':continue
   text,origin=source['plant_text'](c['book'],30,c['seed']);rng=random.Random(c['seed']+100);w=[rng.randrange(30)for _ in range(4)];q=list(range(83));rng.shuffle(q);ct=encrypt(text,w,q);p=default(ct,[t[:n]for t,n in zip(text,SHAPE)]);out=dst/(c['name']+'_packet.json');write(out,p);assert sha(out)==c['packet']['sha256']
   ans=dst/(c['name']+'_answer.json');write(ans,dict(text=text,w=w,q=q,source=origin));assert sha(ans)==c['answer']['sha256'];rows.append(dict(name=c['name'],packet=pin(out),answer=pin(ans),exact_seed_replay=True))
 write(R/'REGENERATION1041.json',dict(status='PASS',plants=len(rows),rows=rows,new_solver_calls=0,scope='Only already-generated and already-graded plants; no unrun gate plant is generated after pilotfailure'))
 clock('closeout_seed_replay_complete',plants=len(rows))
if __name__=='__main__':main()
