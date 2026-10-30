from common742 import *
from verdict742 import *

def freeze():
 clock('stage3_freeze_before')
 assert read(D/'controls.json')['status']=='PASS'
 check=read(D/'CONTROL_CHECKLIST.json');assert all(i['status']=='DONE' for i in check['items'] if i['class']=='VERDICT')
 blocks=read(G/'blocks.json')
 p={'L_attempts':[12,24],'retry':'L24 only if L12 gate fails; same blocks, caps, encoders, order, threshold; within the same 3600-second stage limit','jobs':[{k:v for k,v in b.items() if k!='S'} for b in blocks],'cells':CELLS,'inclusive_cap_each_encoder':60,'second_encoder_only_on_first_UNSAT':True,'first_encoder':'cp','second_encoder':'cnf','K0_per_cell':16,'uniform_per_cell':8,'gate':'at least15of16 K0 joint UNSAT in EACH of the three cells','futility':'after each K0 block, stop just that cell if at least2 actual K0 outcomes are SAT or UNKNOWN; mark unstarted NOT_RUN; time-limit NOT_RUN counts as not UNSAT','order':'K0 L12 then K0 L24 only if needed, then uniform L12 and L24 if that attempt ran; cells WF11 BG00 RF11. Canonical serialized order is L, job, cell.','stage_limit_seconds':3600,'blocks_sha256':sha(G/'blocks.json'),'controls_sha256':sha(D/'controls.json'),'checklist_sha256':sha(D/'CONTROL_CHECKLIST.json'),'source_hashes':{n:sha(D/n) for n in ['common742.py','cp742.py','cnf742.py','check742.py','verdict742.py','pilot742.py','application742.py','controls742.py','validation742.py','final_controls742.py','expand_toy742.py','THEORY_C.md']},'pinned_source_hashes':{r['copy']:r['sha256'] for r in read(D/'PINS.json')},'binomial_chance':binomial(),'descriptive_specificity':'up to4 WF11 plants under BG00/RF11 only if time remains; never gates','verdict_order':VERDICTS,'worker_threads':1,'Eye_not_used':True}
 save(D/'PILOT_PLAN.json',p)
 # Own files only; a real commit is required before the first pilot call.
 subprocess.run(['git','add',str(D)],check=True);subprocess.run([PY,'-B',str(ROOT/'scripts/check_artifact_budget.py')],check=True);subprocess.run(['git','commit','-m','Freeze step 742 compiled relaxation controls and power pilot'],check=True)
 clock('stage3_freeze_checkpoint')

def run():
 clock('stage3_pilot_before');start=time.monotonic();p=read(D/'PILOT_PLAN.json');blocks=read(G/'blocks.json');assert sha(G/'blocks.json')==p['blocks_sha256']
 for n,h in p['source_hashes'].items():assert sha(D/n)==h
 for n,h in p['pinned_source_hashes'].items():assert sha(D/n)==h
 assert all(i['status']=='DONE' for i in read(D/'CONTROL_CHECKLIST.json')['items'] if i['class']=='VERDICT')
 subprocess.run(['git','cat-file','-e','HEAD:'+str((D/'PILOT_PLAN.json').relative_to(ROOT))],check=True)
 with (D/'PILOT_STARTED').open('x') as f:f.write(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n')
 rows=[];passing=None;bykey={};attempted=[]
 def view(L,b,c):
  clock('stage3_L%d_%s_%s'%(L,b['id'],c))
  skip=time.monotonic()-start>=3600 or (b['kind']=='K0' and futile(rows,L,c));es=[]
  if not skip:
   q={'cell':c,'A':41,'gap':L,'S':b['S']};remaining=3600-(time.monotonic()-start)
   if remaining>=1:
    es=[call(q,'pilot_L%d_%s_%s'%(L,b['id'],c),'cp',min(60,remaining))]
    remaining=3600-(time.monotonic()-start)
    if es[0]['status']=='UNSAT' and remaining>=1:es.append(call(q,'pilot_L%d_%s_%s'%(L,b['id'],c),'cnf',min(60,remaining)))
  row={'L':L,'id':b['id'],'kind':b['kind'],'cell':c,'status':combine(es),'encoders':es};rows.append(row);bykey[L,b['id'],c]=row
  save(D/'PILOT_PROGRESS.json',rows);print(json.dumps({k:row[k] for k in ['L','id','cell','status']}),flush=True)
 for L in p['L_attempts']:
  if passing is not None:break
  attempted.append(L)
  for b in blocks:
   if b['kind']=='K0':
    for c in CELLS:view(L,b,c)
  if gate(rows,L):passing=L
 # All K0 views at both frozen attempts receive priority over report-only streams.
 for L in attempted:
  for b in blocks:
   if b['kind']=='uniform':
    for c in CELLS:view(L,b,c)
 # At most four descriptive WF11 cross-cell controls, only from remaining time.
 specific=[]
 for b in read(G/'plants.json')[:2]:
  for c in ['BG00','RF11']:
   if time.monotonic()-start>=3600:break
   q={'cell':c,'A':41,'gap':passing or attempted[-1],'S':b['S']};remaining=3600-(time.monotonic()-start)
   es=[call(q,'specific_'+b['id']+'_'+c,'cp',min(60,remaining))]
   remaining=3600-(time.monotonic()-start)
   if es[0]['status']=='UNSAT' and remaining>=1:es.append(call(q,'specific_'+b['id']+'_'+c,'cnf',min(60,remaining)))
   specific.append({'source':b['id'],'planted':'WF11','cell':c,'status':combine(es),'encoders':es})
 save(D/'SPECIFICITY.json',specific)
 rows=[bykey.get((L,b['id'],c),{'L':L,'id':b['id'],'kind':b['kind'],'cell':c,'status':'NOT_RUN','encoders':[]}) for L in p['L_attempts'] for b in blocks for c in CELLS]
 save(D/'PILOT_ROWS.json',rows)
 # Seal exact serialized outputs before any report consumer summarizes them.
 save(D/'PILOT_SEAL.json',{'rows_sha256':sha(D/'PILOT_ROWS.json'),'plan_sha256':sha(D/'PILOT_PLAN.json'),'calls':[{'path':str(f.relative_to(D)),'sha256':sha(f)} for f in sorted((G/'calls').glob('pilot_*.json'))]})
 v=validate(rows,p);save(D/'PILOT_VALIDATOR.json',v)
 summary={'pilot_pass':passing is not None,'passing_L':passing,'attempted_L':[L for L in p['L_attempts'] if any(r['L']==L and r['encoders'] for r in rows)],'stage_seconds':time.monotonic()-start,'gate_by_L':{str(L):gate(rows,L) for L in p['L_attempts']},'Eye_used':False,'binomial_per_cell':binomial()}
 save(D/'PILOT_SUMMARY.json',summary);(D/'PILOT_TABLE.md').write_text(table(rows))
 if passing is None:save(D/'FINAL.json',finalizer({'pilot_pass':False}))
 clock('stage3_checkpoint')
if __name__=='__main__':{'freeze':freeze,'run':run}[sys.argv[1]]()
