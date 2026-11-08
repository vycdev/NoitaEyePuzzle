"""Freeze and evaluate the whole no-hint tree, only if pilot powered it."""
from ct1195_common import *
from ct1195_tree import run_tree
from ct1195_controls import grade,physical

def ranked(tree):
 rr=[]
 for v in tree['full_SATs']:
  op=G/f'outputs/read_{Path(v["output"]["path"]).stem}.json';assert child('scripts/ct1195_readability.py',[ROOT/v['output']['path'],op],60,'score_'+Path(op).stem)['reason']=='EXIT';sc=read(op);rr.append(v|dict(readability=sc))
 return sorted(rr,key=lambda v:(-v['readability']['score'],v['prefix']))

def main():
 clock('stage3_start');pilot=read(R/'PILOT1195.json')
 if not pilot['stage3_authorized']:
  write(R/'STAGE3_1195.json',dict(status='NOT_RUN_UNPOWERED',gate_cases_generated=0,reason='Frozen pilot power rule failed; task explicitly routes to fallback. No gate credit.'));checkpoint('stage3 fresh no-hint gate withheld by failed synthetic power rule');return
 st=pilot['settings'];prepare=G/'outputs/read_prepare.json';assert child('scripts/ct1195_readability.py',['prepare',prepare],90,'prepare_readability')['reason']=='EXIT'
 write(R/'TREE_FREEZE1195.json',dict(settings=st,budget_per_case=600,before_cases=True,order=pin(R/'LETTER_ORDER1195.json'),engine=pin('generated/pp1191/pp1191_solver'),code=[pin(p) for p in (ROOT/'scripts').glob('ct1195_*.py')],ranking='Top full legal key by frozen A27v3 score, then prefix alphabet order. Language order controls beam retention only.',readability=read(prepare)))
 write(R/'GATE_FREEZE1195.json',dict(tree=pin(R/'TREE_FREEZE1195.json'),before_generation=True,plants=4,nulls=4,seeds=read(R/'RESERVATIONS1195.json'),rule='At least3/4plants >=1007/1027, both legal keys exactly reencrypt identical full packet, all4nulls finish with no A27v3 readable output. Seal all8before grading. 3/4 is marginal.'))
 checkpoint('TREE_FREEZE1195 and GATE_FREEZE1195 before fresh inputs')
 op=G/'outputs/gate_build.json';assert child('scripts/ct1195_packets.py',['gate',op],600,'gate_build')['reason']=='EXIT';pp=read(op);write(R/'GATE_INPUT_SEAL1195.json',pp);rows=[]
 for p in pp['rows']:
  for sp in p['specs']:
   ct=read(ROOT/sp['input']['path'])['ct'];tree=run_tree(ct,f'gate_{p["case"]}_{sp["kind"]}',st,600);rr=ranked(tree);rows.append(dict(case=p['case'],kind=sp['kind'],tree=tree,ranked=rr,selected=rr[0] if rr else None))
 write(R/'GATE_OUTPUT_SEAL1195.json',dict(rows=rows,sealed_before_grading=True,utc=dt.datetime.now(dt.timezone.utc).isoformat()))
 labels=read(ROOT/pp['labels']['path'])['labels']
 for v in rows:
  if v['kind']=='plant':
   a=read(ROOT/labels[v['case']]['answer']['path']);r=v['selected'];v['grade']=grade(dict(status='SAT',output=r['output']) if r else dict(status='CAPPED'),a);v['true_opening_rank']=next((i+1 for i,r in enumerate(v['ranked']) if r['prefix']==a['plaintext'][0][:len(r['prefix'])]),None)
  else:v['grade']=dict(complete=not v['tree'].get('incomplete_depth') and not v['tree']['frontier'],readable=any(r['readability']['accepted_v3'] for r in v['ranked']))
 wins=sum(v['grade'].get('success',False) for v in rows if v['kind']=='plant');nullok=all(v['grade']['complete'] and not v['grade']['readable'] for v in rows if v['kind']=='null')
 write(R/'OWNER_GATE1195.json',dict(status='PASS' if wins>=3 and nullok else 'FAIL',wins=wins,marginal=wins==3,nulls_pass=nullok,rows=rows));clock('stage3_complete');checkpoint('stage3 sealed whole-tree fresh recovery gate')
if __name__=='__main__':main()
