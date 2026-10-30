"""Run once, before generating any new natural packet."""
import pathlib,json,datetime,hashlib
P=pathlib.Path(__file__).resolve().parent
def put(n,x):
    q=P/n
    if q.exists():raise FileExistsError(q)
    q.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
put('START.json',dict(step=541,lane=1,start_utc='2026-10-30T06:32:06Z',start_epoch=1793341926,deadline_utc='2026-10-30T10:32:06Z',budget_seconds=14400,clock='UTC elapsed conservatively charged on never-sleeping Mac',workers=1))
menu=[
('legacy97','Post union of cross-body maximal bijection windows L>=24, strength>=3, literal equalities<=L/4, L*strength>=97'),
('coverage300','Same union with L*strength>=300'),
('coverage32','Same union with L>=32 and L*strength>=97'),
('top1','Maximum L*strength of accepted L>=24 windows, or0; NEW maximum evidence'),
('top8','Sum eight largest L*strength, missing entries zero; NEW sparse evidence aggregation'),
('top8_z','(top8-mean(top8 of16 own protected shuffles))/max(1,sample SD of same); NEW within-packet normalization'),
('cross_same','top8 cross-body minus top8 same-body times ratio of eligible cross/same aligned position pairs; NEW opportunity-matched contrast'),
('long_fraction','Post union coverage L>=40 divided by max(1,coverage L>=24); NEW inherited-baseline ratio'),
('long_short','Post union coverage L>=40 minus half post union coverage24<=L<32; NEW spectral contrast'),
('top8_z_contrast','Z-score of cross_same against16 own protected shuffles, denominator max(1,sample SD); NEW conditional contrast')]
protocol={
'step':541,'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'new_natural_packets_generated':0,'Eye_reads':0,
'ownership':{'write':['results/forced_repeat_incremental_statistic_20261030/','notes/FORCED_REPEAT_INCREMENTAL_STATISTIC_20261030.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md','research map builder outputs'],'avoid_steps':[523,527,531,533,534,535,536,537]},
'source':'Exact532 INSTRUMENT_FREEZE source/book/key closure; unerased489 TB3 A+BE3 source; EDIT_NAMESPACE489000000. K0 development/confirmation. Consecutive32 trial IDs; no language/seed selection.',
'domains':{'lengths':[98,102,117,101,136,123,118,119,113],'open':[24,24,24,5,9,5,20,20,20],'all':1027,'post':867,'protected':'indices0..OPEN inclusive; opening plus distinct fork'},
'doses':[0,5,10,20,30],
'plant':{'endpoints':{'0':0,'5':52,'10':104,'20':206,'30':308},'length_law':'Same532 uniform feasible24..40 partition of half endpoint target: remainder zero or>=24 excluding41..47. Exact489 RNG tags plant/trial/level.','construction':'Copy existing earlier same-packet plaintext span into a later different body. Both endpoints wholly post, nonoverlapping across all events; source lexicographically earlier(body,at). Uniform feasible source then uniform later target. Count both endpoints. Requested copy construction differs from532 external-book double insertion but retains length law.','retry':'No packet replacement. Packing cap10000/motif -> FAILED_CONTROL. Source/key shared across arms.'},
'detector':'Scan cross-body and same-body positive-offset alignments on fixed post domain. Maximal forward bijective windows, emit only changes of right endpoint; L>=24,strength=L-distinct>=3,literal_equalities*4<=L. Same-body overlap legal. Coverage union in867 post positions.',
'candidates':[{'name':a,'definition':b} for a,b in menu],
'shuffle':'SHA256 seeded541000000 + packet id + replicate; Fisher-Yates free tails; opening/fork immutable; preserve per-body histogram; reject adjacent doubles;10000 attempts/body.16 own shuffles per packet for normalization;200 Eye nulls. No outcome selection.',
'power':{'binding':'One independent Eye-sized group Y exceeds nearest-rank95th percentile(rank31) of32 natural groups resampled with replacement from empirical0%. Exact empirical bootstrap, not8v8.','formula':'For each planted y let k=#32 zero values strictly below y. Exact numerator sum_y[k^32+32*k^31*(32-k)], denominator32^33. Same formula at0% is descriptive bootstrap false-exceedance.','increments':'Matched score(dose)-score0: median and central95 empirical range.','MDD':'Smallest10/20/30 with exact power>=.8;5 descriptive only.','development_FER':'Leave-one-group-out0% value strictly above nearest-rank95 percentile of other31.','confirmation_FER':'New0% values strictly above DEVELOPMENT0% rank31 cutoff; require<=.10. Also report confirmation leave-one-out/exact-bootstrap rates.'},
'selection':'Smallest development MDD<=30; ties lower development leave-one-out0% false-exceedance, then higher exact power at MDD, then menu order. None -> STATISTIC_INSENSITIVE and park through step551 inclusive.',
'stages':{
'1':{'cap_minutes':40,'rehearsal':'Serialized full-size positive/null/fault exporter->statistic->exact bootstrap->finalizer->empty rebuild. Positive top1 guaranteed above its0 packet by explicit witness plus exhaustive independent baseline bound certificate. Fault invalid83 label must reject. Exercise every finalizer branch. Any mismatch FAILED_CONTROL stop.'},
'2':{'cap_minutes':60,'trials':[541100000,541100031],'n_per_arm':32},
'3':{'cap_minutes':40,'trials':[541200000,541200031],'n_per_arm':32,'freeze':'Seal selection and selected code hash before generation. Independent quadratic rescan statistic on all160 confirmation packets, including16 shuffle components; zero mismatches. MDD<=30 and confirmation_FER<=.10 else SELECTION_NOT_CONFIRMED and park through551.'},
'4':{'cap_minutes':50,'trials':[541300000,541300031],'laws':['K0','LF4-TC6'],'n_each':32,'bands':'Median and nearest-rank central95 percentiles2.5/97.5(ranks1/32). Flag if absolute median difference > sum of both central95 widths; report separation divided by joint width.'},
'5':{'cap_minutes':30,'seal':'Bands,finalizer,selected statistic,confirmation response and code hashes before cache read. Read exactly once; export S from memory; rebuild never reopens cache.','Eye_cache':'results/eye_first_hazard_schema_safe_recount_20261030/generated/projection.json;bytes8165 SHA256f1d9db4b9c6799bb8f144a04cd97393dcd6a150eff821bab7104165ae951dc0d; same exact path in other clone only if local missing','null_rank':'1+#200 null scores>=Eye; upper-tail p=rank/201','dose':'Confirmation marginal median score by dose; isotonic nondecreasing least-squares five knots. Invert piecewise linearly,no extrapolation; outside -> <0 or >30; flat segments interval-valued.95% interval from2000 whole-group paired bootstrap resamples, fixed541500000 RNG; percentile endpoints retaining censoring. Conditional equivalent copy dose only.'}},
'verdicts':{'FAILED_CONTROL':'Any fixture/physical/independent-statistic/rebuild mismatch: stop,no scoreboard,park through551.','STATISTIC_INSENSITIVE':'No dev MDD<=30:stop,no scoreboard,park through551.','SELECTION_NOT_CONFIRMED':'Confirm MDD>30/none or FER>.10:stop,no scoreboard,park through551.','EXCEEDS_NATURAL':'Eye>K0upper97.5:Heavy+3,Letter-dependent-2,Unknown-1.','WITHIN_NATURAL':'K0lower<=Eye<=K0upper:Heavy-2,Letter-dependent+1,Context+1.','BELOW_NATURAL':'Eye<K0lower:Heavy-3,Letter-dependent+2,Context+1.','KEYLAW_SENSITIVE':'Flag if pre-Eye median-band-separation rule holds OR Eye classification differs by law;halve every change.'},
'controls':'Independent inverse-location decode/exact re-encryption every generated packet; source/key equality across arms,protected opening/tree/domain/no-double audits; independent selected statistic all confirmation; exact power tiny exhaustive oracle; empty report rebuild from serialized rows. Single worker.',
'time':'Check UTC before every stage and checkpoint after.4h from06:32:06Z,10min delivery reserve. Stage/hard cap -> TIME_LIMIT,named incomplete scopes,no downstream release,no scoreboard.',
'safety':'No unknown-key fit,recovery credit,private fixture,historical Eye answer,game,login,external post,other process/settings access. Exact pinned closure only; no broad scratch/results search.'}
put('PROTOCOL.json',protocol)
q=P.parent/'forced_repeat_eye_vs_natural_v2_20261030/INSTRUMENT_FREEZE.json'
put('PRIOR_FREEZE_PIN.json',dict(path=str(q),bytes=q.stat().st_size,sha256=hashlib.sha256(q.read_bytes()).hexdigest()))
put('STATUS.json',dict(stage='protocol_frozen',verdict='PENDING',Eye_reads=0))
print('Protocol frozen',protocol['frozen_utc'])
