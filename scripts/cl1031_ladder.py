import sys;sys.dont_write_bytecode=True
from cl1031_calls import *
from concurrent.futures import ThreadPoolExecutor
RUNGS=[('151',SHAPE),('16',[min(16,n)for n in SHAPE]),('12',[min(12,n)for n in SHAPE]),('8',[min(8,n)for n in SHAPE]),('48',[24,24,0,0,0,0,0,0,0])]
def prepare():
 clock('stage2_freeze');assert read(R/'STAGE1_1031.json')['status']=='PASS';calls=[]
 for j,(label,shape)in enumerate(RUNGS):
  for i in range(6):
   p,answer=exposed(i);p.update(cap=240,cr=[b[:n]for b,n in zip(p['cr'],shape)]);name=f'ladder_{label}_{i}';write(G/f'{name}_packet.json',p);calls.append(dict(name=name,rung=label,shape=shape,plant=i,seed=1031300000+100*j+i,packet=pin(G/f'{name}_packet.json'),answer=str(answer)))
 write(R/'LADDER_PROTOCOL1031.json',dict(status='FROZEN_BEFORE_LADDER',binary=pin(G/'portfolio'),build=pin(R/'PORTFOLIO_BUILD1031.json'),calls=calls,cap=240,rule='At each rung seal all6outputs before grading; require>=5/6owner-rule successes; descend151,16,12,8 stopping first failure; if8passes also try48; no tuning. R* is last passing shape.',full_domain=531441,exposed=True,owner_gate_credit=False))
def run():
 clock('stage2_ladder_start');f=read(R/'LADDER_PROTOCOL1031.json');assert sha(G/'portfolio')==f['binary']['sha256'];ladder=[];best=None
 for label,shape in RUNGS:
  clock('stage2_rung_start',rung=label);cs=[c for c in f['calls']if c['rung']==label]
  def work(c):
   hs,s=call(c['name'],read(c['packet']['path']),4,c['seed']);print(c['name'],s['status'],s['survivor_count'],s['seconds'],flush=True);return dict(**c,summary=s)
  with ThreadPoolExecutor(max_workers=2)as pool:rows=list(pool.map(work,cs))
  seal=R/f'LADDER_{label}_OUTPUT_SEAL1031.json';write(seal,dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_grading=True,outputs=[r['summary']['output']for r in rows]))
  grades=[grade(r)for r in rows];good=sum(g['passed']for g in grades);row=dict(rung=label,shape=shape,crib_letters=sum(shape),passed=good,grades=grades,output_seal=pin(seal));ladder.append(row)
  if good>=5:best=dict(rung=label,shape=shape,crib_letters=sum(shape))
  write(R/'LADDER1031.json',dict(status='RUNNING'if good>=5 and label!='48'else'COMPLETE',r_star=best,rungs=ladder,stopped_first_failure=good<5,owner_gate_credit=False))
  clock('stage2_rung_complete',rung=label,passed=good)
  if good<5:break
 result=read(R/'LADDER1031.json');result['status']='PASS'if best else'FAIL_STOP_151';write(R/'LADDER1031.json',result);clock('stage2_complete',r_star=best)
if __name__=='__main__':{'prepare':prepare,'run':run}[sys.argv[1]]()
