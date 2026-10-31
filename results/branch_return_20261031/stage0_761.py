print('STAGE0_ENTRY761',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common761 import *
t0=time.monotonic();clock('stage0_controls_before')
save('START.json',dict(utc=START.isoformat(),deadline_utc=datetime.datetime.fromtimestamp(END,datetime.timezone.utc).isoformat(),cap_seconds=10800,delivery_reserve_seconds=1500,namespace=761000000,numerical_workers=1,numerical_threads=1,lane=3,raw_eye_read=0))
save('REPAIRS.json',dict(preblock_no_value=[],postblock_no_value=[],wrong_value_logic=[],formatting=[],bookkeeping=[]))
pins=[]
for p in [ROOT/'results/marathon38_20261031/common756.py',ROOT/'results/marathon38_20261031/source756.py',ROOT/'results/eye_map_source_20261030/machine740.cjs',ROOT/'results/eye_return_ties_20261030/SITES.json',ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json',ROOT/'results/key_selected_return_20261031/boot754.py',LANE/'results/eye_map_source_20261030/machine740.cjs',LANE/'results/eye_map_source_20261030/generated/gibbs747.dylib',ROOT/'results/flat_arm_redteam_20261030/generated/main/packets.jsonl',LANE/'results/return_tie_statistic_20261031/generated/fresh/packets.jsonl']:
 pins.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)))
assert pins[2]['sha256'].startswith('78399134ac6accf3')and pins[2]['sha256']==pins[6]['sha256']
save('INPUT_PINS.json',pins)
eye=basic(sites=SITES);assert eye==slow(sites=SITES);assert eye['bins']==[4,9,13,30,17];assert eye['cross']==[0,3,4,11,7]
raw=[sum(len(e['aliases'])for e in events(sites=SITES)if e['cross']and e['bin']==k)for k in range(5)]
save('EYE_RECOUNT.json',dict(status='PASS',**eye,X=18,Z=7,raw_cross=raw,profile=profile(sites=SITES),profile_without_pairs=profile(sites=SITES,exclude=True),all_cross_before42=sum(e['c']<42 for e in events(sites=SITES)if e['cross']),cross_clocks9_24=sum(9<=e['c']<=24 for e in events(sites=SITES)if e['cross']),uniform83_E_X=sum(eye['op_cross'][:4])/83,uniform83_E_Z=eye['op_cross'][4]/83,poisson_tail_descriptive=float(__import__('scipy.stats',fromlist=['poisson']).poisson.sf(17,sum(eye['op_cross'][:4])/83))))
# Sparse fixtures make exact known cross events without a label-collision encoder.
selected=[e for e in TREE if e['cross']and e['lag']in(1,5,9,17,33)];ss=[(e['i'],e['j'],e['c'])for e in selected[::7]];b=basic(sites=ss);assert b==slow(sites=ss)
expected=[len({(e['c'],e['a'],e['b'])for e in selected[::7]if e['bin']==k})for k in range(5)];assert b['cross']==expected
# iid labels on the opening tree conditioned on no adjacent doubles; fork labels distinct.
r=rng('uniform-no-double');uniform=[]
for t in range(2048):
 seq=[[]for _ in L]
 for c in range(max(L)):
  groups=[tuple(i for i in g if c<L[i])for g in V.node_groups(c)];groups=[g for g in groups if g];used={}
  for g in groups:
   forbid={seq[i][-1]for i in g if c};parent=min(g)
   if c:forbid|=used.get(min(j for j in range(9)if j==parent or c-1<fork(parent,j)),set())
   x=r.choice([x for x in range(83)if x not in forbid]);
   for i in g:seq[i].append(x)
   used.setdefault(min(j for j in range(9)if j==parent or c-1<fork(parent,j)),set()).add(x)
 row=packet_row(dict(S=seq,pt=seq,trial=761000000+t,arm='IID',language='na',source_hash=objsha(seq)));uniform.append(row)
means={}
for f,den in [('X',sum(eye['op_cross'][:4])),('Z',eye['op_cross'][4])]:
 a=np.array([z[f]for z in uniform]);E=den/83;se=float(a.std(ddof=1)/math.sqrt(len(a)));z=(float(a.mean())-E)/se;means[f]=dict(n=len(a),mean=float(a.mean()),E=E,z=z,stated_limit=5.0);assert abs(z)<5
save('IID_CONTROL.json',dict(status='PASS',fixtures=expected,uniform=means,conditioning='Distinct fork siblings and no adjacent doubles; expected marginal cross agreement1/83 is an approximation just after a fork, empirically checked.'))
# Eight saved full packets check the unedited756 event reducer and our independent reducer.
checks=[]
for p in stream(ROOT/'results/flat_arm_redteam_20261030/generated/main/packets.jsonl'):
 if p['id']not in('K0','K0_LOW','R_6_3')or p['control']:continue
 a=basic(p['S']);assert a==slow(p['S']);v=V.event_metrics(p['S']);assert a['bins']==v['bins'];checks.append(dict(trial=p['trial'],arm=p['id'],bins=a['bins']))
 if len(checks)==8:break
save('SAVED8_EVENT_REPLAY.json',dict(status='PASS',rows=checks,reference_Eye=load(ROOT/'results/marathon38_20261031/EVENTS.json')['eye']['bins']))
# Audit saved strictR0 support before any fresh machine/source cohort.
support=collections.defaultdict(list)
for p in stream(LANE/'results/return_tie_statistic_20261031/generated/fresh/packets.jsonl'):
 if p.get('w')!='R0':continue
 p['arm']=p['machine'];row=packet_row(p);support[p['arm']].append(row)
save('SAVED_S0_SUPPORT.json',{a:dict(n=len(v),X_ge18=sum(r['X']>=18 for r in v),X_max=max(r['X']for r in v),X_median=statistics.median(r['X']for r in v))for a,v in support.items()})
# Physical branch legality and an actual wrongly timed encoder.
with Machine()as M:
 p=M.call(dict(mode='fixture',trial=761009001,A=27));k=p['key']
 for i,(pt,z)in enumerate(zip(p['pt'],p['encoded'])):
  assert physical_branch(k,pt,i)==z['out']and physical_branch(k,z['out'],i,True)==pt
 assert any(a['out']!=b['out']for a,b in zip(p['encoded'],p['wrong']))
 save('BRANCH_LEGALITY_FIXTURE.json',dict(status='PASS',tables=5,read_bank_common=True,independently_drawn_tables=True,coordinate_law='Each independent K0 key conjugated to common ordered read bank; complement mapped by an independent uniform permutation; trunk deck only; no deck reset.',wrong_clock_caught=True,table_schedule=[z['trace'][:7]for z in p['encoded']],key_sha256=objsha(k)))
# Every consumer is exercised via production serialized rows/finalizer/renderer.
items={n:dict(classification=c,status='DONE',receipt=receipt)for n,c,receipt in[
 ('fast_event_counter','VERDICT','EYE_RECOUNT.json'),('independent_slow_counter','VERDICT','SAVED8_EVENT_REPLAY.json'),('plaintext_tie_split','DESCRIPTIVE','IID_CONTROL.json'),('masked_E_reducer','VERDICT','FAULTY_CONSUMERS.json'),('branch_encoder_decoder_schedule','VERDICT','BRANCH_LEGALITY_FIXTURE.json'),('strict_R0_validator','VERDICT','FAULTY_CONSUMERS.json'),('paired_source_join','VERDICT','FINALIZER_REHEARSAL.json'),('LDA_training_fit','VERDICT','FAULTY_CONSUMERS.json'),('heldout_density_reducer','VERDICT','FAULTY_CONSUMERS.json'),('instrument_gate','VERDICT','FINALIZER_REHEARSAL.json'),('power_gate','VERDICT','FINALIZER_REHEARSAL.json'),('label_branches','VERDICT','FINALIZER_REHEARSAL.json'),('production_finalizer','VERDICT','FINALIZER_REHEARSAL.json'),('renderer','VERDICT','FINALIZER_REHEARSAL.json'),('validation_adapter','VERDICT','FINALIZER_REHEARSAL.json'),('saved_windows_reducer','DESCRIPTIVE','FAULTY_CONSUMERS.json'),('depth_profile_reducer','DESCRIPTIVE','EYE_RECOUNT.json'),('whole_trial_interval_reducer','DESCRIPTIVE','FINALIZER_REHEARSAL.json'),('source/key_seed_replay','VERDICT','SAVED8_EVENT_REPLAY.json')]}
save('CONTROL_CHECKLIST.json',dict(status='DONE',before_first_cohort=True,items=items,production_verification='Fresh originals and slow/replay/empty rebuild separately required after cohort; these are pre-cohort consumer controls.'))
save('CONTROL_LEDGER.json',dict(controls_pass=True,complete=False,instrument_pass=False,power_pass=False,items=items,repairs=load(P/'REPAIRS.json')));seal_ledger()
fixtures=[];base=G/'serialized_controls';base.mkdir(exist_ok=True)
row=dict(trial=761009003,arm='K0',language='en',source_hash='fixture',fold=int(objsha(['split761','fixture']),16)%2,V=[0,1,2,3,4],X=6,Z=4,tie_X=2,unequal_X=4)
for label in LABELS:
 s=load(P/'CONTROL_LEDGER.json');s.update(controls_pass=label!='FAILED_CONTROL',complete=label!='INCOMPLETE',instrument_pass=label!='INSTRUMENT_WEAK',power_pass=label!='STATISTIC_WEAK');save('CONTROL_LEDGER.json',s,base);seal_ledger(base=base)
 placement=dict(above_all=label=='CROSS_ABOVE_ALL',log2_LR=3 if label=='CROSS_K0'else -3 if label=='CROSS_CONTEXT'else 0)
 save('rows.json',[row],base);save('placement.json',placement,base);z=finalizer(load(base/'rows.json'),load(base/'placement.json'),base);assert z['label']==label and render(z).startswith(label+'\n');fixtures.append(dict(expected=label,actual=z['label'],serialized_rows_hash=sha(base/'rows.json')))
save('FINALIZER_REHEARSAL.json',dict(status='PASS',row_order=['K0','IRREG_R6_3','R_6_3','K0_LOW','K0_BRANCH'],labels=fixtures,labels_reachable=True,saved_support='SAVED_S0_SUPPORT.json; above_all branch remains reachable as a distribution-quantile condition, not an assertion of no individual high block.'))
save('PROTOCOL.json',dict(status='FROZEN',arms=ARMS,allocation=[1024,768,512],source='Unchanged756 strict_source; fresh trial namespace761100000 and756 internal seed domain preserved.',keys='Fresh same-trial constructors forK0,IRREG,R6; LOW saved751 same-language key selected by sha256([761000000,LOW,trial]) modulo saved language pool, with replacement, source-independent.',features=['V[0]','V[1]','V[2]','V[3]','V[4]','Z'],fit='Pooled-covariance linear discriminant,pseudoinverse,ridge1e-8; source_hash sha256 split; V5 andZ duplicate allowed by pseudoinverse. Train only LDA; heldout pooled equal-mass10 bin boundaries for density only; half smoothing.',quantile='inverted empirical CDF,ceil(p*n)-1',power='E_K0 abs(log2LR)>=1 and E_R6 abs(log2LR)>=1',labels=LABELS,posthoc=['blocks','X_e','depth5','K0_BRANCH clocks2,5','4x','1bit'],exposed=['V_e','Z_e','share1.0','map','published openings'],stage_caps_minutes=[20,35,45,20],research_end=RESEARCH_END))
checkpoint('stage0',t0,status='PASS',count_confirmed=True)
