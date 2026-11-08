"""Read-only collection of finished m1family1200; never opens Eye inputs."""
from m1r1210_verify import *
JOB=Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-m1family_1200')
J=JOB/'results/m1family_1200/generated'
def main():
 clock('stage0_collect');assert disk('stage0_collect');r=read(J/'RESULT.json');p=read(J/'PROGRESS.json');rows=[];disagreements=[];verified=0
 for name,d in sorted(r['designs'].items()):
  ig=read(J/f'gate_{name}_INPUT_SEAL.json');og=read(J/f'gate_{name}_OUTPUT_SEAL.json');grades=[]
  for i,plant in enumerate(ig['plants']):
   tag=f'gate_{name}_{i}';old=d['gate']['plant_grades'][i];ret=read(J/f'calls/{tag}.json');seal=og['calls'][tag]['seal']
   for field in ('input','output','resource'):
    pp=JOB/seal[field]['path'];assert pin(pp)['sha256']==seal[field]['sha256']
   g=dict(tag=tag,status=ret['status'],seconds=old['seconds'],correct=None,gate_success=False)
   if ret['status']=='SAT':
    a=read(JOB/plant['answer']['path']);assert pin(JOB/plant['answer']['path'])['sha256']==plant['answer']['sha256']
    cfg=a['config'];verify(ret,cfg,a['ciphertext']);verified+=1027
    selected=ret
    if old['selection']['selected']=='reflection':
     k=key(ret);assert k['power']==1;k=k|dict(multiplier=(-k['multiplier'])%83,shift=(k['shift']+28*k['multiplier'])%83,tau=k['tau'][::-1]);selected=ret|dict(key=k,tau=k['tau'],plaintext=[[26-x for x in rr]for rr in ret['plaintext']])
    verify(selected,cfg,a['ciphertext']);verify(a,cfg,a['ciphertext'])
    n=sum(x==y for rr,ss in zip(selected['plaintext'],a['plaintext'])for x,y in zip(rr,ss));g.update(correct=n,total=1027,residuals=1027-n,equivalence_certified=True,all_nine_reencrypted=True,gate_success=n>=1007 and old['seconds']<=1800)
   if(g['correct'],g['gate_success'])!=(old['correct'],old['gate_success']):disagreements.append(dict(tag=tag,original=old,regrade=g))
   grades.append(g)
  nulls=d['gate']['null_grades'];assert all(x['status']=='UNSAT'and not x['readable']for x in nulls)
  successes=sum(x['gate_success']for x in grades);rows.append(dict(name=name,successes=successes,marginal=successes==3,verdict='PASS'if successes>=3 else'FAIL',plants=grades,nulls=nulls,Eye=d['Eye']))
 calls=[]
 for tag,c in sorted(p['completed'].items()):
  calls.append(dict(tag=tag,status=c['status'],seconds=c['seconds'],cap=c.get('cap'),seal=c['seal']))
 dump('JOBCOLLECT1210',dict(utc=utc(),status='PASS'if not disagreements else'DISAGREEMENT',finished_result=pin(J/'RESULT.json'),progress=pin(J/'PROGRESS.json'),freeze_sha256=p['freeze_sha256'],rows=rows,calls=calls,completed_calls=r['completed_calls'],raw_SAT_gate_returns_verified=verified//1027,raw_cells_verified=verified,selected_and_planted_reencryption=True,disagreements=disagreements,Eye_inputs_opened=0,readable_Eye=False))
 print([(x['name'],x['successes'],[g['correct']for g in x['plants']])for x in rows]);checkpoint('stage0 collect and independently regrade finished job')
if __name__=='__main__':main()
