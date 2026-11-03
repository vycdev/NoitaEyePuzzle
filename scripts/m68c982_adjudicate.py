"""Apply the owner's predeclared3/4 gate, preserving the overstrict raw grader."""
from m68c982_common import *
from m68c982_verify import certify

def adjudicate():
 boundary('4 original owner-rule adjudication begin');t=time.monotonic();allcalls=[json.loads(s)for s in(GEN/'CALLS982.jsonl').read_text().splitlines()];verdicts=[]
 for cell in load(OUT/'FREEZE982.json')['order']:
  A,R=cell['A'],cell['rule'];name=f'{R}_A{A}';path=OUT/(name+'_GATE982.json')
  if not path.exists():continue
  raw=load(path);seal=GEN/'seals'/(name+'_gate.json');s=load(seal);rs=[r for r in allcalls if r['cell']==name and r['phase']=='gate'];assert len(rs)==len(s['outputs'])==12000
  byname={r['name']:r for r in rs}
  for ref in s['outputs']:
   r=byname[ref['name']];assert sha(GEN/'calls'/(r['name']+'.in'))==ref['input_sha256']==r['input_sha256'];assert sha(GEN/'calls'/(r['name']+'.jsonl'))==ref['output_sha256']==r['output_sha256']
  good=0;wrongkeys=nullkeys=wrongcaps=nullcaps=truthcaps=0;plantrows=[]
  for i in range(4):
   plant=name+f'_p{i}';a=load(GEN/'answers'/(plant+'.json'));ct=load(GEN/'packets'/(plant+'.json'))['ciphertext'];scores=[];texhaustive=False
   for r in[r for r in rs if r['plant']==plant]:
    hs=[json.loads(x)for x in(GEN/'calls'/(r['name']+'.jsonl')).read_text().splitlines()][:-1];summary=json.loads((GEN/'calls'/(r['name']+'.jsonl')).read_text().splitlines()[-1]);assert len(hs)==summary['hits']==r['hits']and summary['exhaustive']==r['exhaustive']
    if r['kind']=='null':nullkeys+=len(hs);nullcaps+=not r['exhaustive']
    elif r['entry_index']!=a['hidden']:wrongkeys+=len(hs);wrongcaps+=not r['exhaustive']
    else:
     truthcaps+=not r['exhaustive'];texhaustive=r['exhaustive'];certify(r['name']+'_owner_rule',ct,hs,A,R,a['text']);scores=[sum(x==y for x,y in zip(flatten(h['text']),flatten(a['text'])))for h in hs]
   passed=bool(texhaustive and scores and min(scores)>=1007);good+=passed;plantrows.append(dict(plant=plant,pass_threshold=passed,correct_minimum=min(scores)if scores else 0,truth_exhaustive=texhaustive))
  passes=good>=3 and wrongkeys==nullkeys==wrongcaps==nullcaps==0
  row=dict(plaintext_recovered=sum(p['correct_minimum']>=1007 for p in plantrows),cell=name,label='GATE_PASSES'if passes else'GATE_FAILS',recovered=good,correct_minimums=[p['correct_minimum']for p in plantrows],wrong_keys=wrongkeys,null_keys=nullkeys,caps=truthcaps+wrongcaps+nullcaps,truth_caps=truthcaps,wrong_caps=wrongcaps,null_caps=nullcaps,calls=12000,seal_sha256=sha(seal),raw_grader_sha256=sha(path),raw_grader_label=raw['label'],reasons=[]if passes else(['fewer than3/4 successful exhaustive plant recoveries']if good<3 else[])+(['wrong-entry or null key']if wrongkeys or nullkeys else[])+(['wrong-entry or null unresolved cap']if wrongcaps or nullcaps else[]),rule_source='Owner task and FREEZE982.json gate.success, declared before generation; one failed truth case permitted. No search rerun or success-threshold change.')
  save(OUT/(name+'_OWNER_GATE982.json'),row);verdicts.append(row)
 charge('original_rule_adjudication',time.monotonic()-t);save(OUT/'OWNER_GATES982.json',verdicts);save(OUT/'OWNER_RULE_RECOUNT982.json',dict(status='PASS',search_imported=False,sealed_cells=len(verdicts),truth_cap_rule='A true-entry cap fails that plant; wrong-entry or null caps fail the cell.',passes=sum(v['label']=='GATE_PASSES'for v in verdicts)));boundary('4 original owner-rule adjudication checkpoint');return verdicts

def eyes():
 # Called only after the original serial runner has exited, preserving one worker.
 freeze=load(OUT/'FREEZE982.json')
 for rel,h in freeze['owned_scripts'].items():assert sha(ROOT/rel)==h,rel
 for name,h in freeze['libs'].items():assert sha(GEN/name)==h,name
 verdicts=load(OUT/'OWNER_GATES982.json')if(OUT/'OWNER_GATES982.json').exists()else adjudicate();cells=[]
 from m68c982_run import eye
 for j,cell in enumerate(load(OUT/'FREEZE982.json')['order']):
  A,R=cell['A'],cell['rule'];name=f'{R}_A{A}';v=next((v for v in verdicts if v['cell']==name),None)
  if v is None:continue
  p=OUT/(name+'_EYE982.json');e=load(p)if p.exists()else None
  if v['label']=='GATE_PASSES'and e is None:
   boundary('3 deferred Eye after original-rule grader correction '+name)
   assert used()+cell['pilot_only_eye_forecast_seconds']*1.5+120<12000,'TIME_LIMIT: insufficient machine reserve for deferred Eye'
   e=eye(j,cell)
  cells.append(dict(gate=v,eye=e))
 save(OUT/'CELLS982.json',cells);boundary('3 all authorized Eye runs checkpoint')
if __name__=='__main__':eyes()if len(sys.argv)>1 and sys.argv[1]=='eyes'else adjudicate()
