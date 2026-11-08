"""Exposed development ladder and exact-key equivalence grading."""
from fd1194_calls import *
from fd1194_readability import score
from concurrent.futures import ThreadPoolExecutor

def grade(row,out):
 if row['kind']=='null':
  f=score(out['witnesses'][0]['plaintext'])if out.get('witnesses')else None
  return dict(status=out['status'],correct=None,readable=f['accepted_v3']if f else False if out['status']=='UNSAT'else None,complete=out['status']in('SAT','UNSAT'),success=out['status']=='UNSAT'or bool(f is not None and not f['accepted_v3']),features=f,seconds=out.get('seconds'))
 a=read(ROOT/row['answer']['path']);assert out['status']!='UNSAT','Known legal planted deck rejected'
 correct=None;equiv=False
 if out.get('witnesses'):
  w=out['witnesses'][0];assert independent(a['model'],a['key'],a['plaintext'])==a['ct'];assert independent(a['model'],w['key'],w['plaintext'])==a['ct'];correct=sum(x==y for r,s in zip(w['plaintext'],a['plaintext'])for x,y in zip(r,s));equiv=True
 return dict(status=out['status'],correct=correct,exact=correct==1027,equivalent=equiv,success=correct is not None and correct>=1007,seconds=out.get('seconds'))

def batch(rows,cap,tag):
 jobs=[(read(ROOT/r['input']['path']),cap,f'{tag}_{i}')for i,r in enumerate(rows)]
 with ThreadPoolExecutor(max_workers=2)as ex:outs=list(ex.map(lambda j:call(*j),jobs))
 write(R/f'{tag.upper()}_ALL_OUTPUT_SEAL1194.json',dict(outputs=[o['receipt']for o in outs],all_outputs_sealed_before_answer_reveal=True))
 return outs

def main():
 clock('stage3_start');assert read(R/'REDUCED_CONTROLS1194.json')['status']=='PASS';assert read(R/'FULL_CONTROLS1194.json')['status']=='PASS';names=read(R/'HOSTS1194.json')['selected'];cap=150;rungs=['NH24','C12','G12','R']
 write(R/'EXPOSED_BUDGET1194.json',dict(before_calls=True,hosts=names,rungs=rungs,plants_each=2,cap_seconds=cap,rows=len(names)*len(rungs)*2,worker_lanes=2,maximum_child_seconds=len(names)*len(rungs)*2*(cap+3),maximum_wall_seconds=len(names)*len(rungs)*(cap+3),stage_deadline=(START+dt.timedelta(seconds=7800)).isoformat(),solver=pin('scripts/fd1194_solver.py'),calls=pin('scripts/fd1194_calls.py'),no_language_objective=True,Lstar='Cheapest information rung solved at>=98% with exact legal re-encryption on BOTH exposed plants. Order R,G12,C12,NH24. Full legal SAT below98% does not power a rung.'))
 checkpoint('stage3 freeze sixteen150s exposed calls before plants')
 buildspec=G/'inputs/build_dev.json';write(buildspec,dict(phase='dev',names=names,rungs=rungs,cases=2,with_nulls=False));assert child(['scripts/fd1194_build.py',buildspec],60,'build_dev')['reason']=='EXIT'
 packets=read(R/'DEV_INPUT_SEAL1194.json')['rows'];rows=[]
 for rung in rungs:
  for name in names:
   rs=[r for r in packets if r['name']==name and r['rung']==rung];outs=batch(rs,cap,f'dev_{name}_{rung}');grades=[grade(r,o)for r,o in zip(rs,outs)];rows.append(dict(name=name,rung=rung,grades=grades,solved_both=all(g['success']for g in grades)));write(R/'EXPOSED_LADDER1194.json',dict(rows=rows))
 selected=[]
 for name in names:
  powered=[r['rung']for r in rows if r['name']==name and r['solved_both']];star=next((r for r in reversed(rungs)if r in powered),None);selected.append(dict(name=name,Lstar=star))
 write(R/'LSTAR1194.json',dict(rows=selected));clock('stage3_complete')
if __name__=='__main__':main()
