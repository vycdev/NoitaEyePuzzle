print('776_FREEZE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from reference776 import *
from reduce776 import *
from low776 import Server,predict
clock('stage2_supplement_start');bb=books();proof=[]
# Both constructors use byte-pinned740; the native LOW acceleration must accept precisely the same first candidate as751.
with Server()as server:
 for q in rows(G/'K0_LOW_control_keys.jsonl'):
  k=server.key(q['trial'],len(q['key']['read']),q['language']);assert digest(k)==digest(q['key']),(q['index'],k['draws'],q['key']['draws']);proof.append(dict(index=q['index'],draws=k['draws'],key_hash=digest(k),native_predict_difference=predict(k,q['language'])-k['predicted_total']))
assert max(abs(q['native_predict_difference'])for q in proof)<1e-9
save('LOW_PREDICTOR_CONTROL.json',dict(status='PASS',exact_original_keys=40,max_abs_difference=max(abs(q['native_predict_difference'])for q in proof),rows=proof))
jsproof={}
for m in ['LF4_TC6','QT_TC6_3']:
 jobs=[];expected=[]
 for q in rows(G/(m+'_control_keys.jsonl')):
  b=bb[q['book_index']];r=RNG(776024000+q['index']);pts=[];n=Native(q['key'])
  for j in range(250):
   at=r.below(len(b['tokens'])-49);pts.append(b['tokens'][at:at+49].tolist())
  jobs.append(dict(key=q['key'],pts=pts));expected.append([n.encode(p)for p in pts])
 inp=G/(m+'_js_jobs.json');out=G/(m+'_js_reference.json');save(inp.name,jobs,G);child(['node','--single-threaded','--v8-pool-size=1',str(P/'keys776.cjs'),'reference',str(inp),str(out)],'original_codec_'+m);assert load(out)==expected;jsproof[m]=dict(full_encryptions=10000,hash=digest(expected))
save('ORIGINAL_CODEC_CONTROLS.json',dict(status='PASS',machines=jsproof))
# Consumer faults are real alternate implementations; every faulty output is serialized before validation.
def validate_row(r):
 assert r['lag']==r['clock']-r['fork'];assert r['rate']==r['hits']/r['trials'];assert r['bodies']==['E1','W1'];assert r['left']==r['donor'];assert r['primary']==PRIMARY
 assert all((r['left'][t]!=r['right'][t])==(t in r['S'])for t in range(len(r['left'])))
 assert r['left_cipher'][:r['fork']]==r['right_cipher'][:r['fork']]
 mask=load(P/'PROTOCOL.json')['masks'][0];assert r['mask']==mask['mask']
 return True
q=next(rows(G/'K0_control_keys.jsonl'));n=Native(q['key']);b=bb[q['book_index']];mask=load(P/'PROTOCOL.json')['masks'][0];at,a,c=replay_source(b,mask,[24,32],776025000,0);ca=n.encode(a);cc=n.encode(c)
base=dict(lag=4,clock=28,fork=24,hits=0,trials=100,rate=0.,bodies=['E1','W1'],left=a,right=c,donor=a[:],S=[24,32],primary=PRIMARY[:],left_cipher=ca,right_cipher=cc,mask=mask['mask']);assert validate_row(base)
faults={}
for name in ['lag_from_f_plus1','mask_off_by_one','bodies_swapped','independent_keys','zero_as_rate','report_pooled_primary','tied_left_unequal','bound_as_estimate']:
 r=copy.deepcopy(base)
 if name=='lag_from_f_plus1':r['lag']=r['clock']-(r['fork']+1)
 if name=='mask_off_by_one':r['mask']=r['mask'][1:]+'!'
 if name=='bodies_swapped':r['left'],r['right']=r['right'],r['left'];r['bodies']=r['bodies'][::-1]
 if name=='independent_keys':r['right_cipher']=Native(list(rows(G/'K0_control_keys.jsonl'))[1]['key']).encode(c)
 if name=='zero_as_rate':r['rate']=cp(0,100)[1]
 if name=='report_pooled_primary':r['primary'].append('R_6_4')
 if name=='tied_left_unequal':r['right'][28]=(r['left'][28]+1)%len(b['alphabet'])
 if name=='bound_as_estimate':r['hits']=1;r['rate']=cp(1,100)[1]
 path=G/'faults'/name;path.mkdir(parents=True,exist_ok=True);save('row.json',r,path);caught=False
 try:validate_row(load(path/'row.json'))
 except AssertionError:caught=True
 assert caught,name;faults[name]=dict(detected=True,row_hash=sha(path/'row.json'))
counts=np.zeros((8,2,1),np.uint64);counts[::2,0,0]=5;counts[::2,1,0]=4;counts[1::2,1,0]=10;meta=[dict(language='en'if i%4<2 else'fi')for i in range(8)];v=selected(counts,[[24],[24,25]],10,meta,776026000);wrong=int(counts[:,:,-1].sum(axis=0).argmax());assert v['best_index']==0 and wrong==1
faults['Sstar_picked_read_same_half']=dict(detected=True,correct_best=v['best_index'],faulty_best=wrong,heldout_correct_rate=v['rate'])
save('FAULTY_CONSUMERS.json',dict(status='PASS',faults=faults,body_swap_note='Equality itself is symmetric; body provenance and role validation catches the wrong consumer. This is not falsely claimed as a change of equality rate.'))
# Rehearse empty rebuild with row-count assertions and real reducer, then seal every branch.
counts_path=G/'fixture_counts.npy';np.save(counts_path,counts);save('fixture_metadata.json',meta,G);a=selected(counts,[[24],[24,25]],10,meta,776026000);e=G/'empty_fixture';e.mkdir(exist_ok=True);z=np.load(counts_path);assert z.shape[0]==8;d=selected(z,[[24],[24,25]],10,load(G/'fixture_metadata.json'),776026000);assert canon(a)==canon(d);save('EMPTY_REBUILD_REHEARSAL.json',dict(status='PASS',rows=8,hash=digest(a)))
# Restore the finalizer's real sealed control state; repairs come from the ledger, never a fixture default.
reps=load(P/'REPAIRS.json');ledger=dict(failed_control=False,main=False,repairs=reps);seal(ledger)
check=load(P/'CONTROL_CHECKLIST.json');receipts={'site_counter':'EYE_RECOUNT.json','source_sampler':'SCANNER_CONTROLS.json','key_laws':'LOW_PREDICTOR_CONTROL.json','native_pair_simulator':'CODEC_CONTROLS.json','codec759_replay':'CODEC_CONTROLS.json','independent_scanner':'SCANNER_CONTROLS.json','toy_enumerator':'TOY_CONTROLS.json','delay_theorem':'DELAY_CONTROLS.json','mask_mutants':'MASK_MUTANTS.json','split_selector':'FAULTY_CONSUMERS.json','cluster_reducer':'EMPTY_REBUILD_REHEARSAL.json','zero_bound':'FAULTY_CONSUMERS.json','primary_report_branch':'FAULTY_CONSUMERS.json','finalizer':'FINALIZER_REHEARSAL.json','renderer':'FINALIZER_REHEARSAL.json','empty_rebuild':'EMPTY_REBUILD_REHEARSAL.json','hit_validator':'SCANNER_CONTROLS.json','object_replay':'SCANNER_CONTROLS.json','stage1_saved_rows':'SAVED_FIRST_RETURNS.json','calibration':'PROTOCOL.json','NEAR2':'PROTOCOL.json','null_residual':'PROTOCOL.json'}
for name,c in check.items():c.update(status='DONE',receipt=receipts[name],scope='consumer rehearsal; actual final-table validation follows census'if c['role']=='VERDICT'else'predeclared DESCRIPTIVE consumer; late or absent table has zero weight')
save('CONTROL_CHECKLIST.json',check);save('CONTROL_SEAL.json',dict(status='DONE',checklist_hash=sha(P/'CONTROL_CHECKLIST.json'),ledger_hash=sha(P/'CONTROL_LEDGER.json'),before_first_cohort=True,pins=[dict(path=str(p.relative_to(ROOT)),sha256=sha(p))for p in sorted(P.glob('*.py'))]+[dict(path=str(P.relative_to(ROOT)/'core776.cpp'),sha256=sha(P/'core776.cpp'))]));save('STAGE2_FREEZE_CHECKPOINT.json',dict(status='DONE',clock=clock('stage2_freeze_checkpoint')))
