print('776_STAGE0_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common776 import *
from decision776 import decide,render,finalizer
clock('stage0_start')
save('START.json',dict(start_utc=START.isoformat(),hard_deadline_utc=datetime.datetime.fromtimestamp(END,datetime.timezone.utc).isoformat(),delivery_reserve_seconds=1500,namespace_min=776000000,lane=3,raw_eye_reads=0,owned_paths=['results/fork_signature_20261031','notes/FORK_SIGNATURE_20261031.md','notes/pending/step776_IDEAS_ROWS.md'],forbidden_steps=[774,775],workers=1,watcher_origin='results/solver_portfolio_eye_20261031/watch765.cpp',watcher_adapter='Own child process_time heartbeat replaces external CPU introspection; local paths only.'))
reps={k:[]for k in ['pre_no_value','post_no_value','logic','formatting','bookkeeping']};save('REPAIRS.json',reps)
sites=load(ROOT/'results/eye_return_ties_20261030/SITES.json');ss=[z['site']for z in sites['per_site']if z['lag']<=32];by=collections.defaultdict(list)
for i,j,t in ss:by[i,j].append(t)
masks=[]
for pair,f,end in [((0,1),24,48),((6,8),20,41)]:
 eq=set(by[pair]);s=''.join('='if t in eq else'!'for t in range(f,end+1));runs=[]
 for ch,g in itertools.groupby(enumerate(s),lambda x:x[1]):
  v=list(g);runs.append(dict(equal=ch=='=',start=f+v[0][0],end=f+v[-1][0],length=len(v)))
 masks.append(dict(pair=list(pair),bodies=[NAMES[i]for i in pair],fork=f,end=end,mask=s,runs=runs,returns_in_window=s.count('='),all_returns=len(eq),first_return_lag=min(eq)-f))
# The four first-bin sites are explicitly represented by their committed lag fields.
first=[dict(site=z['site'],lag=z['lag'])for z in sites['per_site']if 1<=z['lag']<=4]
recount=dict(status='PASS',total_returns=len(ss),two_pair_returns=sum(len(by[p])for p in[(0,1),(6,8)]),other_pair_returns=len(ss)-sum(len(by[p])for p in[(0,1),(6,8)]),first_bin=first,masks=masks,plaintext_equalities_at_proposed_sparse_S=[25-2,22-1],raw_eye_reads=0)
assert recount['total_returns']==66 and recount['two_pair_returns']==29
assert [v['first_return_lag']for v in masks]==[4,4]
assert sorted(x['lag']for x in first)==[1,3,4,4]
save('EYE_RECOUNT.json',recount)
menus=[]
for i,extras in enumerate([[25,26,27,32,33,34,35],[21,22,23,27,31,32,33,35,36,40]]):
 f=masks[i]['fork'];sets=[]
 for n in range(len(extras)+1 if i==0 else 4):
  for c in itertools.combinations(extras,n):sets.append([f,*c])
 menus.append(sets)
assert list(map(len,menus))==[128,176]
save('PROTOCOL.json',dict(masks=masks,menus=menus,primary=PRIMARY,report_only=REPORT,split='key index even training, odd held out; equal counts, balanced language/books in each half',selection='highest training exact-string rate, lexicographic S tie break; own best S each machine; heldout only for rates',bootstrap_resamples=2000,labels=['FAILED_CONTROL','INCOMPLETE','UNRESOLVED','SIGNATURE_K0','SIGNATURE_DELAY','SIGNATURE_WEAK'],posthoc=['two pairs chosen by return count','mask endpoints','S menus','LR form','threshold100'],no_key_fit=True,no_rare_event_estimator=True,stage4='DESCRIPTIVE zero weight'))
pins=['results/map_corner_redteam_20261031/core759.cpp','results/map_corner_redteam_20261031/keys759.cjs','results/tie_kernel_source_20261031/R63_DELAY_THEORY.json','results/tie_kernel_source_20261031/KERNEL_TABLES.json','results/tie_kernel_source_20261031/NULL_FAILURES.json','results/tie_kernel_source_20261031/NULL_FAILURE_REPLAY.json','results/r6_delay_sweep_redteam_20261030/generator.cjs','results/r6_delay_sweep_redteam_20261030/mechanics.py','results/flat_arm_redteam_20261030/factory751.cjs','results/action_strength_dose_v2_20261030/reused611/machines599.cjs','results/eye_return_ties_20261030/SITES.json','results/key_selected_return_20261031/boot754.py','results/solver_portfolio_eye_20261031/watch765.cpp']
save('INPUT_PINS.json',[dict(path=p,bytes=(ROOT/p).stat().st_size,sha256=sha(ROOT/p))for p in pins])
# Serialize every reachable final label, invoke the actual sealed-state finalizer and renderer.
base={m:{i:dict(keys=4096,rate=.01,hits=20)for i in ['MASK1','MASK2']}for m in PRIMARY};base['LR']={i:dict(bounds=[1,2],estimate=1.5)for i in ['MASK1','MASK2','joint']}
ledger=dict(failed_control=False,main=False,repairs=reps);fixtures={}
for label in ['FAILED_CONTROL','INCOMPLETE','UNRESOLVED','SIGNATURE_K0','SIGNATURE_DELAY','SIGNATURE_WEAK']:
 q=copy.deepcopy(base);s=copy.deepcopy(ledger)
 if label=='FAILED_CONTROL':s['failed_control']=True
 if label=='INCOMPLETE':q['K0']['MASK1']['keys']=0;q['K0']['MASK1']['rate']=None
 if label=='UNRESOLVED':q['LR']['joint']['bounds']=[1,1000];q['R_6_3']['MASK1']['hits']=0
 if label=='SIGNATURE_K0':q['LR']={i:dict(bounds=[.001,.01],estimate=.005)for i in ['MASK1','MASK2','joint']}
 if label=='SIGNATURE_DELAY':q['LR']={i:dict(bounds=[10,20],estimate=15)for i in ['MASK1','MASK2','joint']};q['LR']['joint']['bounds']=[100,400]
 d=G/'rehearsal'/label;d.mkdir(parents=True,exist_ok=True);save('rows.json',q,d);seal(s);out=finalizer(load(d/'rows.json'),d);assert out==label and (d/'FINAL_RENDER.txt').read_text().startswith(label+'\n');fixtures[label]=dict(expected=label,actual=out,serialized_hash=sha(d/'rows.json'),render_hash=sha(d/'FINAL_RENDER.txt'))
seal(ledger);save('FINALIZER_REHEARSAL.json',dict(status='PASS',fixtures=fixtures))
# Checklist is sealed as PENDING until real consumer mutations and native controls complete; no cohort may start before DONE.
checks=['site_counter','source_sampler','key_laws','native_pair_simulator','codec759_replay','independent_scanner','toy_enumerator','delay_theorem','mask_mutants','split_selector','cluster_reducer','zero_bound','primary_report_branch','finalizer','renderer','empty_rebuild','hit_validator','object_replay','stage1_saved_rows','calibration','NEAR2','null_residual']
save('CONTROL_CHECKLIST.json',{k:dict(role='DESCRIPTIVE'if k in ['stage1_saved_rows','calibration','NEAR2','null_residual']else'VERDICT',status='DONE'if k in ['site_counter','finalizer','renderer']else'PENDING',receipt='EYE_RECOUNT.json'if k=='site_counter'else'FINALIZER_REHEARSAL.json'if k in ['finalizer','renderer']else None)for k in checks})
save('STAGE0_CHECKPOINT.json',dict(status='DONE',clock=clock('stage0_checkpoint'),masks=[q['mask']for q in masks],checklist='PENDING instrument controls before first cohort'))
