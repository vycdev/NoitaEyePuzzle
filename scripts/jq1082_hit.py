"""Seal/push emitted puzzle keys before independent physical and A27 review."""
from jq1082_common import *
import math
def push_seal(path):
 subprocess.run(['git','add','--',str(path.relative_to(ROOT))],check=True)
 subprocess.run([PY,'-B','scripts/check_artifact_budget.py'],check=True)
 subprocess.run(['git','-c','pack.threads=1','commit','-m','step1082 seal emitted puzzle key before independent scoring'],check=True)
 for _ in range(12):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','--autostash','origin','main'],check=True)
 raise RuntimeError('SEAL_PUSH_FAILED_NO_SCORE')
def main():
 records=[]
 if(R/'EYE1082_M69-09.json').exists():
  z=read(R/'EYE1082_M69-09.json')
  if z['legal_keys']:records.append(dict(source='M69-09',keys=z['legal_keys'],output=z['output']))
 for p in sorted((G/'production1021/calls').glob('*.json')):
  z=read(p)
  if z['hits']:records.append(dict(source='1021',call=pin(p),kind=z['kind'],rank=z['rank'],keys=z['hits']))
 for p in sorted((G/'production1021/attempts').glob('*_PARTIAL_KEYS.json')):records.append(dict(source='1021_partial',call=pin(p)))
 for p in sorted((G/'m69_test').glob('KEY_SEAL_*.json')):records.append(dict(source='M69_test',seal=pin(p)))
 assert records,'NO_EMITTED_KEY_NO_REVIEW'
 target=R/'CANDIDATE_SEAL1082.json';write(target,dict(before_independent_scoring=True,records=records,utc=dt.datetime.now(dt.timezone.utc).isoformat(),solved=False));commit=push_seal(target)
 score=definitions(ROOT/'scripts/tp1078_hit.py',{'score'},dict(math=math))['score']
 physical=definitions(ROOT/'scripts/m69c_989_reference.py',{'Rand','ordering','tables','codec'},dict(math=math))
 reviewed=[]
 for item in records:
  if item['source']=='M69-09':
   ct=read(OLD/'generated/EYE_INPUT.json')['ciphertext']
   for seed in item['keys']:
    pt=physical['codec'](8,seed,ct,True);assert pt is not None and physical['codec'](8,seed,pt)==ct
    reviewed.append(dict(source='M69-09',seed=seed,all1027_reencrypted=True,text=[''.join(ABC[a]for a in b)for b in pt],a27v3=score(pt)))
  elif item['source']in ['1021','1021_partial']:
   import jq1056_runner as m
   row=read(ROOT/item['call']['path']);jobs=m.production_plan();job=next(x for x in jobs if x['name']==row.get('name',row.get('call')));packet=m.validate_packet(job['raw_input'],27);checker=m.physical_module()
   raw=[json.loads(s)for s in (G/'production1021'/row['output_path']).read_text().splitlines()]if item['source']=='1021'else row['emitted']
   for h in [x for x in raw if'q'in x]:
    assert checker.encrypt('M61_A4',h['w'],h['q'],h['text'],27)==packet['ct']and checker.decode('M61_A4',h['w'],h['q'],packet['ct'],27)==h['text']
    pt=m.mapped_bodies(h['text']);reviewed.append(dict(source='1021',kind=job['kind'],rank=job['rank'],all1027_reencrypted=True,w=h['w'],q=h['q'],text=[''.join(ABC[a]for a in b)for b in pt],a27v3=score(pt)))
  else:
   z=read(ROOT/item['seal']['path']);inp=read(G/'m69_test'/z['machine']/'INPUTS.json');ct=inp['eye']if z['kind'].startswith('eye')else inp['nulls'][int(z['kind'][4:])]['ciphertext'];j=inp['proposal']['j']
   for seed in z['keys']:
    pt=physical['codec'](j,seed,ct,True);assert pt is not None and physical['codec'](j,seed,pt)==ct
    reviewed.append(dict(source=z['machine'],kind=z['kind'],seed=seed,all1027_reencrypted=True,text=[''.join(ABC[a]for a in b)for b in pt],a27v3=score(pt)))
 comparison=read(R/'MENU1082.json')if(R/'MENU1082.json').exists()else'No matched menu denominator available yet; do not infer a rate advantage.'
 write(R/'HIT_REVIEW1082.json',dict(status='LEGAL_PUZZLE_KEY_REVIEW',pre_score_push=commit,rows=reviewed,matched_decoys=comparison,solved=False,readable_claim='Inspect verbatim text; A27 acceptance alone is not a solved claim.'))
 note=ROOT/'notes/QUEUE_RUN_20261105.md';old=note.read_text()if note.exists()else'';note.write_text('**ALERT: a legal puzzle key was emitted and sealed/pushed before independent A27 scoring. See HIT_REVIEW1082; no solved claim.**\n\n'+old)
 print(canon(dict(status='LEGAL_KEY_REVIEW',keys=len(reviewed),seal_commit=commit,solved=False)))
if __name__=='__main__':main()
