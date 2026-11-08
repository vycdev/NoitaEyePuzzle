"""Freeze before the fresh no-hint gate, if pilot power authorises it."""
from sp1198_tree import *
from sp1198_stage2 import certify
from sp1198_controls import grade,physical

def ranked(ct,certs,tag):
 rows=[]
 for i,c in enumerate(certs):
  if c['result']['status']!='SAT':continue
  op=G/f'outputs/{tag}_read{i}.json';assert child('scripts/sp1198_readability.py',[ROOT/c['result']['output']['path'],op],60,f'{tag}_read{i}')['reason']=='EXIT';rows.append(c|dict(readability=read(op)))
 return sorted(rows,key=lambda r:(-r['readability']['score'],r['prefix']))

def main():
 clock('stage3_start');p=read(R/'PILOT1198.json')
 if p['status']!='POWERED':
  write(R/'GATE_ROUTE1198.json',dict(status='NOT_RUN_UNPOWERED',fresh_cases_generated=0,reason='No mode certified the true12letterprefix and full key on an exposed plant with both iid packets dead. Route to exact legality census.'));clock('stage3_skipped');checkpoint('stage3 no fresh gate absent no-hint power route to exact census');return
 mode=p['chosen_mode'];dec=next(d for d in p['decisions'] if d['mode']==mode);order=read(G/'inputs/branch_order.json');op=G/'outputs/read_prepare.json';assert child('scripts/sp1198_readability.py',['prepare',op],90,'prepare_readability')['reason']=='EXIT'
 settings=dict(mode=mode,B=p['B'],depth=12,F_MAX=dec['F_MAX'],per_case_budget=p['per_case_budget'],**order)
 write(R/'TREE_FREEZE1198.json',dict(settings=settings,before_generation=True,ranking='Highest frozen A27v3 score among certified full keys, prefix indices tie break.',report_threshold=read(op),code=[pin(q) for q in (ROOT/'scripts').glob('sp1198_*')],binary=pin(G/'sp1198_solver')))
 write(R/'GATE_FREEZE1198.json',dict(before_generation=True,tree=pin(R/'TREE_FREEZE1198.json'),seeds=read(R/'RESERVATIONS1198.json'),rule='At least3/4plants >=1007/1027; every residual certified by planted and recovered legal keys reencrypting every body exactly; all4nulls completed and no readable output. All8outputs sealed before answers. 3/4marginal.'))
 checkpoint('TREE_FREEZE1198 GATE_FREEZE1198 before four bilingual fresh plants and matched nulls')
 out=G/'outputs/gate_build.json';assert child('scripts/sp1198_gatebuild.py',[out],600,'gate_build')['reason']=='EXIT';packet=read(out);write(R/'GATE_INPUT_SEAL1198.json',packet);rows=[]
 for case in packet['cases']:
  ct=read(ROOT/case['input']['path'])['ct'];tag=f'gate_{case["kind"]}{case["case"]}';st=time.monotonic();o=treecall(dict(model=host('LP'),ct=ct,**{k:v for k,v in settings.items() if k!='per_case_budget'}),.8*settings['per_case_budget'],tag);certs=certify(ct,o,settings['per_case_budget']-(time.monotonic()-st),tag);rr=ranked(ct,certs,tag);rows.append(case|dict(tree=profile(o),ranked=rr,selected=rr[0] if rr else None))
 write(R/'GATE_OUTPUT_SEAL1198.json',dict(rows=rows,sealed_before_grading=True,utc=dt.datetime.now(dt.timezone.utc).isoformat()))
 labels=read(ROOT/packet['labels']['path'])['labels'];counts=[];wins=0;nullok=True
 for row in rows:
  if row['kind']=='plant':
   a=read(ROOT/labels[row['case']]['answer']['path']);sel=row['selected'];g=grade(sel['result'] if sel else dict(status='CAPPED'),a);counts.append(g.get('correct',0) or 0);wins+=bool(g.get('success'));row['grade']=g;row['true_opening_rank']=next((i+1 for i,c in enumerate(row['ranked']) if c['prefix']==a['plaintext'][0][:12]),None)
  else:
   row['grade']=dict(readable=any(c['readability']['accepted_v3'] for c in row['ranked']),complete=any(l['RESOLVED'] for l in row['tree']['levels']));nullok &= row['grade']['complete'] and not row['grade']['readable']
 write(R/'OWNER_GATE1198.json',dict(status='PASS' if wins>=3 and nullok else 'FAIL',wins=wins,per_plant_counts=counts,marginal=wins==3,nulls_pass=nullok,rows=rows));clock('stage3_complete');checkpoint('stage3 all eight fresh no-hint outputs sealed independent owner-gate grading')
if __name__=='__main__':main()
