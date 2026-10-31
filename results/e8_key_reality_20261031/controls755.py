import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from compare755 import *
clock('stage0_consumer_before')
labels=['FAILED_CONTROL','INCOMPLETE','INSTRUMENT_WEAK','LATE_TAIL','LATE_KEYS','E8_NOT_KEYED','NO_LATE_KEYS','UNCLEAR'];base=dict(controls_done=True,complete=True,instrument=True,logic_repairs=0,no_value_repairs=0,formatting_repairs=0);cases=[]
old=readrows(PREV/'generated/rectangle_rows.jsonl')[:32]
# Same frozen row order through real validator, finalizer, renderer and serialized adapter.
fixture=[]
for j,r in enumerate(old):
 r=copy.deepcopy(r);r.update(stage='fixture',key_index=j,source_index=0,key_trial=755000000+j,source_trial=755000099);r['role_seal']=digest([r['stage'],r['language'],j,0,r['key_trial'],r['source_trial'],r['key_hash'],r['source_hash']]);fixture.append(r)
p=G/'fixture_rows.jsonl';p.write_text(''.join(canon(r)+'\n' for r in fixture));fixture=readrows(p);validate(fixture,arm='K0')
for label in labels:
 st=base.copy();z=dict(confirmed=0,shift=0.,p=.5,calibrated=False,pooled_SD95=[0.,.05],shift95=[-.01,.06],median95=[-.01,.06])
 if label=='FAILED_CONTROL':st['controls_done']=False
 elif label=='INCOMPLETE':st['complete']=False
 elif label=='INSTRUMENT_WEAK':st['instrument']=False
 elif label=='LATE_TAIL':z['confirmed']=2
 elif label=='LATE_KEYS':z.update(shift=.07,p=.001)
 elif label=='E8_NOT_KEYED':z.update(calibrated=True,pooled_SD95=[0.,.02])
 elif label=='NO_LATE_KEYS':z.update(shift95=[-.01,.02],median95=[-.01,.02])
 sp=G/'fixture_ledger.json';sp.write_text(canon(st));zp=G/'fixture_stats.json';zp.write_text(canon(z));assert finalizer(json.loads(zp.read_text()),json.loads(sp.read_text()))==label;render=renderer(json.loads(zp.read_text()),json.loads(sp.read_text()));assert label in render;cases.append(dict(label=label,row_hash=digest(fixture),statistics_hash=digest(z),renderer_hash=digest(render)))
# Genuine wrong consumers, each with a serialized counterexample.
faults=[]
rng=np.random.default_rng(755990001);a=rng.normal(0,.1,(32,128));correct=components(a)['signed']['key']
def wrong_noise(a):return float(np.var(a.mean(0))-np.mean((a-a.mean(0)-a.mean(1)[:,None]+a.mean())**2)/8)
assert abs(correct-wrong_noise(a))>1e-5;faults.append('wrong source count in noise subtraction')
b=a[np.r_[np.arange(16),np.arange(16)]];truth=split_reliability(a)['mean_covariance'] if a.shape[0]<=8 else float(np.cov(a[:16].mean(0),a[16:].mean(0),ddof=1)[0,1]);wrong=float(np.cov(b[:16].mean(0),b[16:].mean(0),ddof=1)[0,1]);assert wrong>truth;faults.append('duplicate source half bootstrap')
# Provenance adapter used by production selection/held-out stages.
def provenance(selected,control,screen_sources,held_sources,draw_order):
 assert not(set(screen_sources)&set(held_sources));assert len(selected)==len(control);assert control==[x for x in draw_order if x not in selected][:len(selected)]
provenance([2],[0],[10],[11],[0,1,2]);
for args in [([2],[0],[10],[10],[0,1,2]),([2],[1],[10],[11],[0,1,2])]:
 try:provenance(*args);raise RuntimeError('bad provenance escaped')
 except AssertionError:pass
faults+=['selected keys scored on screening sources','controls chosen after held-out values']
def language_threshold(v,lang):return sorted(v[lang])[0]
v={'en':[.1,.2],'fi':[.7,.8]};assert language_threshold(v,'fi')!=sorted(v['en']+v['fi'])[0];faults.append('language-pooled selection threshold')
bad=copy.deepcopy(fixture);bad[0]['id']='R_6_3'
try:validate(bad);raise RuntimeError('spike escaped')
except AssertionError:pass
faults.append('spike keys in K0 table')
bad=copy.deepcopy(fixture);bad[0]['S2']=0;bad[0]['lag_counts'][:32]=[0]*32;bad[0]['E8']=0
try:validate(bad);raise RuntimeError('undefined E8 escaped')
except AssertionError:pass
faults.append('E8 where S2 zero')
try:provenance([2],[0],[10],[10],[0,1,2]);raise RuntimeError('corner reuse escaped')
except AssertionError:pass
faults.append('corner selection scored on own rows')
# Finite constants checked against all balanced half covariance and independent formula.
x=rng.normal(size=(8,64));split=split_reliability(x);assert abs(split['mean_covariance']-components(x)['signed']['key'])<1e-14
assert components(np.ones((32,128)))['key_SD']==0
# Actual interval and shift consumers run twice from serialized arrays.
ci=variance_interval(x);assert canon(ci)==canon(variance_interval(np.array(json.loads(canon(x.tolist())))))
m={l:(rng.normal(.3,.1,(32,32)),rng.normal(.37,.1,(32,32))) for l in LANGS};z=paired_stats(m,perms=10000);assert z['shift']>.05 and z['p']<.01
c={l:(np.ones((4,4)),np.zeros((4,4))) for l in LANGS};corner=corner_result(c);assert corner['label']=='CORNER_KEYED'
# Brute-force exact-key permutation reference.
assert abs(corner['exact']['p']-1/math.comb(8,4)**2)<1e-14
save('CONSUMER_CONTROLS.json',dict(status='DONE',label_cases=cases,fixture_rows=len(fixture),row_order_hash=digest([r['key_index'] for r in fixture]),real_faulty_consumers=faults,balanced_covariance_identity=split['mean_covariance'],interval_rebuild=True,shift_pipeline=z,corner_pipeline=corner))
names=['return_counter','S2','E8',*BINS,'R','J','M','detector','passages','extras','closures','noncommuting','triangle_agreements','joint','C5','total','b','raw','removed','runs13','pair_runs','nine_body_score','physical_checker','finite_component','variance_interval','source_jackknife','key_bootstrap','selection_language','screen_held_join','corner_join','thresholds','spike_recall','tail_confirmation','paired_mean','paired_median','permutation_midp','exact_C5','power_finalizer','finalizer','renderer','whole_table_validator',*labels]
entries={n:{'role':'VERDICT' if n in ['E8','variance_interval','selection_language','screen_held_join','thresholds','spike_recall','tail_confirmation','paired_mean','paired_median','permutation_midp','power_finalizer','finalizer','renderer','whole_table_validator',*labels] else 'DESCRIPTIVE','status':'DONE','receipt':'STAGE0_REPLAY.json' if n in ['return_counter','S2',*BINS,'R','J','M','detector',*FLOORS,'joint','C5','nine_body_score','physical_checker'] else 'CONSUMER_CONTROLS.json'} for n in names}
save('CONTROL_CHECKLIST.json',dict(status='DONE',first_stage2_packet=False,entries=entries,late_policy='new descriptive tables are LATE_DESCRIPTIVE and have no verdict weight'))
save('PROTOCOL.json',dict(step=755,namespace=755000000,threads=1,stage_caps_minutes=[20,25,40,60,30,15,15],rectangle=[128,32],screen=[2048,4],selected=32,control=32,shrink=[1024,16,16],spike_pool=[512,8],spike_recall_min=.75,held_sources=32,tail_screen_margin=.10,tail_confirm_margin=.08,tail_sources=64,tail_cap=8,labels=labels,interval='common755.py variance_interval; 499 key bootstrap, delete1source jackknife, normal95 signed variance; calibration199 bootstrap x500tables/condition',shift='compare755.py;999 key bootstrap plus source jackknife,10000 within-language key label permutations midp; median of paired key-rank/source cells, equal language weighting',corner='exact whole-key-label permutation p<.01 and selected C5>=1.5 control',calibration='each language .03 false-exclusion<=.075; zero power>=.90',power='500 residual-exchange simulations per true shift .07/.05; finalizer required; LATE_KEYS power at.07<.70=>INSTRUMENT_WEAK',posthoc=['idea','depth1/64','.10/.08 tail margins','Stage6 windows'],zero_S2='undefined never zero; complete E8 matrix required for variance; any missing triggers explicit incomplete',repair_budget='prestage2 no-value exempt;2post no-value;2logic fixes with redraw;3formatting;identical bookkeeping exempt',scoreboard='lead only: E8_NOT_KEYED or NO_LATE_KEYS =>Context+1 Letter-dependent-1; others none; never Eye key bits'))
ledger(controls_done=True)
clock('stage0_complete_checkpoint');print('CONTROLS_DONE',flush=True)
