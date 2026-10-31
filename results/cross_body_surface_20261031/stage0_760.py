print('760_SCRIPT_ENTERED',flush=True)
import faulthandler;faulthandler.enable();faulthandler.dump_traceback_later(80,repeat=True)
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common760 import *
from slow760 import recount

def main():
 t=time.monotonic();clock('stage0_before')
 save('START.json',dict(utc=START.isoformat(),cap_seconds=10800,reserve_seconds=1500,workers=1,namespace=760000000,python='/Users/vycdev/eyeloop/venv/bin/python',bootstrap=str(BOOT),clock='UTC elapsed charged awake; nonsleeping Mac'))
 paths=[ROOT/'results/marathon38_20261031/common756.py',ROOT/'results/map_corner_confirm_20261031/core752.py',ROOT/'results/eye_map_source_20261030/common747.py',ROOT/'results/eye_map_source_20261030/machines739.cjs',BOOT]
 save('PINS.json',dict(pins=[dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size)for p in paths]))
 save('REPAIRS.json',dict(preblock_no_value=[],postblock_no_value=[],wrong_value_logic=[],formatting=[],bookkeeping=[]))
 save('PROTOCOL.json',dict(d_bins=DB,lag_bins=LB,primaries=PR,mask='Only direct paired positions of own detector passages; either orientation; alias-union by position-node; no transitive closure.',E='Op times sum squared label frequencies after longest-opening mask OPEN; plug-in finite-block expectation, not an unbiased iid estimator.',language_gate='All verdict arms in both streams must pass EN/FI shift <= half pooled prose K0-R6 gap.',source_gate='Both K0/R6 prose-map differences <= half prose gap; nonzero same-sign gaps.',split='SHA256(760000002/trial) first4 little endian modulo2; all arms of trial together.',fit='Pooled within-class LDA on train prose K0_LOW vs R6; pinv rcond1e-10. No further fitting. Held-out pooled10 equal-mass quantile bins, add.5.',power='Both expected absolute log2 LR >=1 bit under each arm in prose K0_LOW/R6 and MAP K0/R6.',partial_auc='Held-out conditional pair-weighted AUC within five strata cut at pooled train prose within-body2-12 quintiles.',reliability='Fixed opportunity-hash halves, Spearman-Brown; ceiling sqrt(reliabilities). Sampling diagnostic with dependent positions, not a rigorous population bound.',labels=LABELS,repair_limits=dict(no_value=2,logic=2,formatting=3),stage_caps_minutes=[20,35,30,20,10],posthoc=['All bins, primaries, E, M, thresholds8x/2x and model arms chosen after earlier exposed Eye statistics, frozen here before a new Eye value.'],exposed_eye=['old64 adjacent/D.819684','S2 raw66 and same-clock73','within-body132/564','b110.904','opening tree and detector map'],raw_eye_opens=0))
 # Known SITES numbers, no raw Eye input.
 z=zero(sites=load(ROOT/'results/eye_return_ties_20261030/SITES.json')['surviving']);assert z==dict(bins=[4,9,13,30,17],positions=[50,62,148,514,1152])
 replay=[]
 for p in stream(MAP/'packets.jsonl'):
  if p.get('control'):continue
  zz=zero(p['S']);v=V.event_metrics(p['S']);assert zz['bins']==v['bins']and zz['positions']==v['positions'];replay.append(dict(trial=p['trial'],id=p['id'],zero=zz))
  if len(replay)==8:break
 # Fixture: unique node labels except for three isolated, named agreements.
 S=[[CANON[OFF[i]+t]+100 for t in range(L[i])]for i in range(9)]
 picked=[];used=set()
 for di,li in [(0,0),(2,2),(5,3)]:
  r=next(r for r in RECS if r[3]==di and r[4]==li and r[0]not in used and r[1]not in used)
  used.update(r[:2]);picked.append(r)
  for i in range(9):
   for q in range(L[i]):
    if CANON[OFF[i]+q]==r[1]:S[i][q]=r[0]+100
 a=surface(S,[]);expected=[0]*35
 for r in picked:expected[r[2]]+=1
 assert a['raw']['C']==expected
 slow=recount(S,[]);assert all(slow[tag][f]==a[tag][f]for tag in slow for f in ('C','Op'))
 # Direction-sensitive mask fixture at both offset signs.
 H=[dict(i=0,j=3,start=40,other_start=44,length=6),dict(i=1,j=5,start=50,other_start=47,length=5)]
 aa=surface(S,H);ss=recount(S,H);assert all(aa[tag][f]==ss[tag][f]for tag in ss for f in ('C','Op'))
 # Small iid tree controls only: no cipher/key/source draws. Familywise diagnostic z<=6.
 rng=np.random.default_rng(760000010);prim=[]
 for q in range(96):
  s=[[-1]*n for n in L]
  for clock0,groups in GROUPS.items():
   for g in groups:
    prev=s[g[0]][clock0-1]if clock0 else -1;x=int(rng.integers(82 if clock0 else 83));x+=int(clock0>0 and x>=prev)
    for i in g:s[i][clock0]=x
  assert all(all(x!=y for x,y in zip(b,b[1:]))for b in s)
  v=surface(s,[]);prim.append([v['M']['primary'][p]['A']for p in PR])
 ar=np.array(prim);zs=ar.mean(0)/ar.std(0,ddof=1) # Single-block SD scale stated in advance, not SE of mean.
 assert np.max(np.abs(zs))<=6
 save('COUNTER_CONTROLS.json',dict(status='PASS',d0_saved=replay,d0_sites=z,known_fixture=dict(expected_C=expected,pairs=[list(r)for r in picked]),slow_equal=True,mask_both_signs=True,iid=dict(n=96,mean_A=ar.mean(0).tolist(),block_sd=ar.std(0,ddof=1).tolist(),z_of_zero_on_block_sd=zs.tolist(),bound=6,note='Plug-in p2 is upward biased in finite blocks; tree/no-double correlations remain. This is a broad zero-scale instrument check, not a test of unbiasedness.')))
 # Real faulty numerical consumers, not metadata flags.
 faults={}
 bodyop=sum(1 for i in range(9)for j in range(i+1,9)for c in range(fork(i,j)+1,min(L[i],L[j],fork(i,j)+65)))
 assert bodyop!=sum(z['positions']);faults['alias_per_body_pair']=dict(bad=bodyop,good=sum(z['positions']))
 wronglag=[sum(1 for i,j,c,lag,a,b in ZERO if lo<=c-2<=hi)for lo,hi in V.BINS];assert wronglag!=z['positions'];faults['wrong_fork']=wronglag
 real=next(stream(MAP/'packets.jsonl'));p2=flatness(real['S'])[0];bad=flatness(real['S'],True)[0];assert p2!=bad;faults['unmasked_E']=dict(good=p2,bad=bad)
 goodm=set(mask_keys(H));badm=set(mask_keys(H,True));assert goodm!=badm;faults['wrong_offset_sign']=dict(good=len(goodm),bad=len(badm),symmetric_difference=len(goodm^badm))
 assert all(R[:,7]<np.array(L)[R[:,5]])and all(R[:,8]<np.array(L)[R[:,6]]);faults['past_body_end']=dict(valid=len(R),bad_extra=sum(1 for i in range(9)for t in range(L[i],max(L))))
 # Finalizer uses a sealed serialized ledger for every frozen label, same row order.
 d=G/'control_rehearsal';d.mkdir(exist_ok=True);base=dict(controls_pass=True,complete=True,source_light=PR,power_pass=True,sealed_before_eye=True,eye_open_attempts=1,repairs=load(P/'REPAIRS.json'),items={'all':dict(status='DONE')})
 fixture=[]
 for m,t0 in [('K0_LOW',760001000),('R_6_3',760001001)]:
  r=dict(surface(real['S'],real['H']),stream='FIXTURE',arm=m,id=m,trial=t0,language='en',fold=fold(t0));fixture.append(r)
 cases=[('FAILED_CONTROL',dict(controls_pass=False),{}),('INCOMPLETE',dict(complete=False),{}),('SOURCE_HEAVY',dict(source_light=[]),{}),('STATISTIC_WEAK',dict(power_pass=False),{}),('CROSS_BOTH_OUT',{},dict(both_out=True)),('CROSS_K0',{},dict(prose_log2_LR=3,map_log2_LR=1)),('CROSS_CONTEXT',{},dict(prose_log2_LR=-3,map_log2_LR=-1)),('SOURCE_DEPENDENT',{},dict(prose_log2_LR=3,map_log2_LR=0)),('CROSS_NEITHER',{},dict(prose_log2_LR=0,map_log2_LR=0))]
 got=[]
 for label,changes,eye in cases:
  state=dict(base,**changes);save('CONTROL_LEDGER.json',state,d);save('CONTROL_STATE_SEAL.json',dict(ledger_sha256=sha(d/'CONTROL_LEDGER.json')),d);save('rows.json',fixture,d)
  zz=finalizer(load(d/'rows.json'),dict(both_out=False,prose_log2_LR=0,map_log2_LR=0,**eye)if not any(k in eye for k in ('both_out','prose_log2_LR','map_log2_LR'))else dict(dict(both_out=False,prose_log2_LR=0,map_log2_LR=0),**eye),d/'CONTROL_LEDGER.json');assert zz['label']==label;assert renderer(zz).startswith(label+'\n');got.append(label)
 for name,mutation in [('training_density',lambda: density([dict(r,stream='PROSE',fold=0)for r in fixture],lambda r:0,'K0_LOW','R_6_3','PROSE')),('early_eye',lambda: early_eye_test(fixture,base,d)),('duplicate_join',lambda:validate_rows(fixture+fixture))]:
  try:mutation()
  except AssertionError:faults[name]='CAUGHT'
  else:raise AssertionError('fault survived '+name)
 # Inverted ratio changes the actual decisive branch.
 assert decision(base,dict(both_out=False,prose_log2_LR=3,map_log2_LR=1))!=decision(base,dict(both_out=False,prose_log2_LR=-3,map_log2_LR=-1));faults['inverted_LR']='CAUGHT by analytic probability/orientation witness'
 # Frozen source-gate and LDA consumers rehearsed through actual tables and rows.
 fitrows=[]
 for trial in range(760002000,760002160):
  for streamid,arms in [('PROSE',['K0','K0_LOW','R_6_3']),('MAP',['K0','R_6_3','IRREG_R6_3'])]:
   for m in arms:
    r=copy.deepcopy(fixture[0]);r.update(stream=streamid,trial=trial,id=m,arm=m,language='en'if trial%2 else 'fi',fold=fold(trial));v=(trial%7)*.05+(12 if m in('K0','K0_LOW')else -12)
    for p in PR:r['M']['primary'][p].update(A=v,C=20,E=20-v,Op=100)
    fitrows.append(r)
 tabs=summarize(fitrows);sg=source_gate(tabs);assert all(v['source_light']for v in sg.values());model=fit_power(fitrows,PR);assert model['power_pass'];assert not set(model['train_trials'])&set(model['densities']['prose']['heldout_trials'])
 save('CONSUMER_CONTROLS.json',dict(status='PASS',faults=faults,reachable_labels=got,fixture_model=model,serialized_order=[r['id']for r in fixture]))
 names={'surface_counter':'VERDICT','slow_recount':'VERDICT','opening_tree':'VERDICT','d0_events':'DESCRIPTIVE','flatness_E':'VERDICT','passage_mask':'VERDICT','primary_reducer':'VERDICT','source_gate':'VERDICT','reliability_reducer':'DESCRIPTIVE','whole_trial_join':'VERDICT','LDA_fit':'VERDICT','density_bins':'VERDICT','power_gate':'VERDICT','partial_AUC':'DESCRIPTIVE','Stage1_tie_split':'DESCRIPTIVE','Stage1_label':'DESCRIPTIVE','all_label_branches':'VERDICT','finalizer':'VERDICT','renderer':'VERDICT','validation_adapter':'VERDICT','early_eye_guard':'VERDICT'}
 items={k:dict(role=v,status='DONE',receipt='COUNTER_CONTROLS.json'if k in('surface_counter','slow_recount','opening_tree','d0_events','flatness_E','passage_mask')else 'CONSUMER_CONTROLS.json')for k,v in names.items()}
 save('CONTROL_CHECKLIST.json',dict(items=items,first_cohort_started=False));save('CONTROL_LEDGER.json',dict(items=items,controls_pass=True,complete=False,source_light=[],power_pass=False,sealed_before_eye=False,eye_open_attempts=0,repairs=load(P/'REPAIRS.json')));seal_state()
 save('PRE_COHORT_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),code={n:sha(P/n)for n in ['common760.py','slow760.py','stage0_760.py']},checklist_sha256=sha(P/'CONTROL_CHECKLIST.json'),ledger_sha256=sha(P/'CONTROL_LEDGER.json')))
 checkpoint('stage0',t,status='PASS',raw_eye_opens=0)

def early_eye_test(rows,base,d):
 state=dict(base,sealed_before_eye=False);save('CONTROL_LEDGER.json',state,d);save('CONTROL_STATE_SEAL.json',dict(ledger_sha256=sha(d/'CONTROL_LEDGER.json')),d);finalizer(rows,dict(both_out=False,prose_log2_LR=0,map_log2_LR=0),d/'CONTROL_LEDGER.json')
if __name__=='__main__':main()
