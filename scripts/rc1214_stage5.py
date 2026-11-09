"""Descriptive root-only legality tail for variants without a recovery gate."""
from rc1214_model import *
from rc1214_workers import wave

def stage5():
 clock('stage5_before');disk('compiler');subprocess.run(['clang++','-std=c++17','-O3','scripts/rc1214_root_variant.cpp','-o',str(G/'solver_root_variant')],check=True)
 audit=wave([dict(tag='root_chart_audit',spec=dict(config=config('CARRY'),ct=[[0]]),cap=30,binary='generated/rc1214/solver_root_variant',args=[-99,0])],workers=1)[0]
 assert audit['status']=='PASS'
 for vi,(_,vid,_)in enumerate(VARIANTS):
  assert audit['charts'][vi]==[[chart(vid,b,x)for x in range(83)]for b in range(9)]
 control_jobs=[];ad=read(R/'ADMISSION1214.json')
 for name,vid,_ in VARIANTS:
  witness=read(ROOT/next(r['physical']['witness']['path']for r in ad['rows']if r['variant']==name));control_jobs.append(dict(tag='root_control_'+name,spec=dict(config=cfg(name),ct=witness['ciphertext'],supplied=witness['key'],sigma=witness['sigma']),cap=30,binary='generated/rc1214/solver_root_variant',args=[0,vid]))
 co=wave(control_jobs);assert all(o['status']=='SURVIVES'for o in co)
 write(R/'ROOT_VARIANT_QA1214.json',dict(status='PASS',chart_values_checked=6*9*83,known_full_size_controls=6,cells_each=1027,controls=[dict(tag=o['tag'],status=o['status'])for o in co],audit=pin(G/'outputs/root_chart_audit.json'),no_recovery_credit=True))
 rows=[];packets=read(G/'inputs/root_packets.json');jobs=[];meta={}
 for name,vid,_ in VARIANTS:
  gp=R/f'GATE1214_{name}.json'
  if gp.exists()and read(gp)['status']=='PASS':continue
  for p in packets:
   tag=f'tail_{name}_{p["tag"]}';meta[tag]=name;jobs.append(dict(tag=tag,spec=dict(config=cfg(name),ct=p['ct']),cap=180,binary='generated/rc1214/solver_root_variant',args=[0,vid]))
 write(R/'TAIL_PLAN1214.json',dict(calls=[dict(tag=j['tag'],cap=j['cap'],variant=meta[j['tag']])for j in jobs],binary=pin(G/'solver_root_variant'),root_QA=pin(R/'ROOT_VARIANT_QA1214.json'),scope='Stage5 explicit descriptive necessary-root legality; no chronological search, letters, language scores or recovery credit. Uses the already exposed Stage1 Eye/parent packets, not a new raw-input read. No actual recovery decode without admission, owner gate and pushed freeze.'))
 checkpoint('stage5 chart audit and legal root controls before descriptive tail')
 unrun=[]
 for pos in range(0,len(jobs),2):
  if remaining()<180+1200:unrun=jobs[pos:];break
  oo=wave(jobs[pos:pos+2]);rows.extend([o|dict(variant=meta[o['tag']],descriptive_only=True,plaintext_recovery=False)for o in oo]);write(R/'TAIL_LEGALITY1214.json',dict(rows=rows,unrun=[dict(tag=j['tag'],cap=j['cap'])for j in jobs[pos+2:]],scope='Necessary root filter only; SURVIVES is not SAT; caps UNKNOWN; no ungated plaintext search.'));checkpoint('descriptive root legality '+str(len(rows))+'/'+str(len(jobs)))
 write(R/'TAIL_LEGALITY1214.json',dict(rows=rows,unrun=[dict(tag=j['tag'],cap=j['cap'])for j in unrun],scope='Necessary root filters only. SURVIVES is not SAT; CAPPED is UNKNOWN. No decode of an ungated host.'))
 clock('stage5_complete',calls=len(rows));checkpoint('stage5 descriptive legality complete or time bounded')
if __name__=='__main__':stage5()
