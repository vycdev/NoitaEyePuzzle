"""Descriptive root-only legality tail for variants without a recovery gate."""
from rc1214_model import *
from rc1214_workers import wave

def stage5():
 clock('stage5_before');disk('compiler');subprocess.run(['clang++','-std=c++17','-O3','scripts/rc1214_root_variant.cpp','-o',str(G/'solver_root_variant')],check=True);rows=[];packets=read(G/'inputs/root_packets.json');unrun=[]
 for name,vid,_ in VARIANTS:
  gp=R/f'GATE1214_{name}.json'
  if gp.exists()and read(gp)['status']=='PASS':continue
  jobs=[dict(tag=f'tail_{name}_{p["tag"]}',spec=dict(config=cfg(name),ct=p['ct']),cap=180,binary='generated/rc1214/solver_root_variant',args=[0,vid])for p in packets]
  for pos in range(0,len(jobs),2):
   if remaining()<180+1200:unrun.extend(jobs[pos:]);break
   oo=wave(jobs[pos:pos+2]);rows.extend([o|dict(variant=name,descriptive_only=True,plaintext_recovery=False)for o in oo]);write(R/'TAIL_LEGALITY1214.json',dict(rows=rows,unrun=[dict(tag=j['tag'],cap=j['cap'])for j in unrun],scope='Stage5 explicitly authorized necessary root legality only; same Stage1 Eye/parents, no chronological or fitted plaintext search and no recovery or gate credit.'));checkpoint(name+' descriptive root legality tail wave')
  if remaining()<180+1200:break
 write(R/'TAIL_LEGALITY1214.json',dict(rows=rows,unrun=[dict(tag=j['tag'],cap=j['cap'])for j in unrun],scope='Necessary root filters only. SURVIVES is not SAT; CAPPED is UNKNOWN. No decode of an ungated host.'))
 clock('stage5_complete',calls=len(rows));checkpoint('stage5 descriptive legality complete or time bounded')
if __name__=='__main__':stage5()
