print('759_VALIDATION_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import run759 as R
from run759 import *
import source759 as S
import stages759 as W
import decision759 as V
import numpy as np

def bfs_recount(q):
 data,hs,n=R.detect(q['S']);adj=collections.defaultdict(set)
 for h in hs[:n]:
  for d in range(h.n):
   x=OFF[h.i]+h.s+d;y=OFF[h.j]+h.u+d;adj[x].add(y);adj[y].add(x)
 seen=set();sizes=[]
 for x in sorted(adj):
  if x in seen:continue
  todo=collections.deque([x]);seen.add(x);size=0
  while todo:
   p=todo.popleft();size+=1
   for z in adj[p]:
    if z not in seen:seen.add(z);todo.append(z)
  sizes.append(size)
 return dict(R=sum(sizes),J=len(sizes),M=sum(sizes)-len(sizes),component_sizes=sorted(sizes))

def distinct_slow(Sq):
 # Independent declared-opening-node construction. It never uses the fast trie.
 seen=[set() for _ in range(5)];opp=[set() for _ in range(5)]
 for i,j,f in S.TREE:
  for lag in range(1,65):
   t=f+lag
   if t>=min(L[i],L[j]):continue
   b=0 if lag<=4 else 1 if lag<=8 else 2 if lag<=16 else 3 if lag<=32 else 4
   gi=min(k for k in range(9) if k==i or (min(i,k),max(i,k)) in S.FORK and S.FORK[min(i,k),max(i,k)]>t)
   gj=min(k for k in range(9) if k==j or (min(j,k),max(j,k)) in S.FORK and S.FORK[min(j,k),max(j,k)]>t)
   edge=(t,min(gi,gj),max(gi,gj));opp[b].add(edge)
   if Sq[i][t]==Sq[j][t]:seen[b].add(edge)
 return list(map(len,seen)),list(map(len,opp))

def stage4():
 checkpoint('stage4_start');R.native();col=collections.defaultdict(list);packets=0
 # First produce the requested prose events, before comparing against756.
 for q in rows(LANE3/'results/flat_arm_redteam_20261030/generated/main/packets.jsonl'):
  if q['id'] not in ['K0','R_6_3'] or q['control']:continue
  r=R.returns(q['S']);col[q['id']+'/'+q['language']].append(r['event_bins']);col[q['id']+'/all'].append(r['event_bins']);packets+=1
 out={k:dict(n=len(v),bins=[V.describe([a[b] for a in v]) for b in range(5)],Eye=[4,9,13,30,17],bin17_32_index=3) for k,v in col.items()}
 save('PROSE_EVENTS.json',dict(status='REPORT_ONLY',packets=packets,cells=out));checkpoint('stage4_prose_event_table_sealed',packets=packets)
 # Same independent event counter on all752 originals, then compare published756 summary.
 cols=collections.defaultdict(list);slow=0
 for q in rows(LANE1/'results/map_corner_confirm_20261031/generated/main/packets.jsonl'):
  if q['control']:continue
  fast=R.returns(q['S'])['event_bins'];cols[q['id']].append(fast)
  if slow<16:
   independent,opp=distinct_slow(q['S']);assert fast==independent,(fast,independent);assert opp==[50,62,148,514,1152],opp;slow+=1
 published=read(ROOT/'results/marathon38_20261031/EVENTS.json');diff=[];summary={}
 for arm,values in cols.items():
  med=[statistics.median(x[b] for x in values) for b in range(5)];old=[x['quantiles']['median'] for x in published['cells'][arm]['bins']];summary[arm]=dict(n=len(values),medians=med,published=old)
  if med!=old:diff.append(dict(arm=arm,ours=med,published=old))
 save('MAP_EVENT_COMPARISON.json',dict(status='REPORT_ONLY',cells=summary,discrepancies=diff,independent_slow_packets=slow,opportunities=[50,62,148,514,1152],ordering_qualification='An early read of756 EVENTS schema/head exposed IRREG first-bin values before prose table. No counter change or decision depended on it; the actual comparison followed sealed prose table.'))
 checkpoint('stage4_complete',event_discrepancies=len(diff))

def independent_physical(k,pt,cipher):
 # Label locations rather than deck pulls; separate Python implementation.
 A=len(k['read']);d=k['d'];inv=np.argsort(np.array(k['actions']+[k['S']],np.int32),axis=1);read=np.array(k['read']);kind=k['kind'];location=np.argsort(k['deck']);queue=[-1]*d
 for t,(a,c) in enumerate(zip(pt,cipher)):
  shift=sum(x+1 for x in queue if x>=0)
  if kind=='RAIL':sites=2*((np.arange(A)+shift)%41)
  elif kind=='IRREG':sites=read[(np.arange(A)+shift)%A]
  else:sites=read
  assert location[c]==sites[a]
  found=np.flatnonzero(sites==location[c]);assert len(found)==1 and int(found[0])==a
  emitted=np.flatnonzero(location==sites[a]);assert len(emitted)==1 and int(emitted[0])==c
  old=queue[0] if d else a;location=inv[A if old<0 else old,location]
  if d:queue=queue[1:]+[a]
 return len(pt)

def validate():
 checkpoint('validation_start');R.native();repairread=read(D/'CONTROL_LEDGER.json');assert repairread['logic_repairs']<=2
 totals={};bfs_receipts=[];replay_candidates=[]
 for stage in ['pilot','main']:
  folder=G/stage;expected={(r['trial'],r['id']):r for r in rows(folder/'rows.jsonl')};seen=set();n_orig=n_null=chars=0;current={};balanced=collections.Counter();source_count=0
  for s in rows(folder/'sources.jsonl'):S.hard_check(s['pt'],S.plan(s['w']));source_count+=1
  for q in rows(folder/'packets.jsonl'):
   key=q['trial'],q['id'];assert key not in seen;seen.add(key)
   r=W.measured(q);assert canon(r)==canon(expected[key]),key
   if not q['control']:
    for pt,cipher in zip(q['pt'],q['S']):chars+=independent_physical(q['key'],pt,cipher)
    n_orig+=1;current[q['id']]=q
    if stage=='main' and q['id']=='K0_w2' and balanced[q['language']]<8:balanced[q['language']]+=1;replay_candidates.append((q['trial'],q['index']))
   else:
    parent=current[q['parent_id']];assert parent['packet_hash']==q['parent_hash'];recomputed=W.null_packet(parent);assert canon(recomputed)==canon(q),key;n_null+=1
   if stage=='main' and q['trial'] in {t for t,i in replay_candidates}:
    slow=bfs_recount(q);assert all(slow[f]==r[f] for f in slow);ev,opp=distinct_slow(q['S']);assert ev==r['event_bins'];assert opp==[50,62,148,514,1152];bfs_receipts.append(dict(trial=q['trial'],id=q['id'],R=slow['R'],J=slow['J'],M=slow['M']))
  assert seen==set(expected);V.validate(list(expected.values()),stage);totals[stage]=dict(originals=n_orig,nulls=n_null,physical_characters=chars,sources=source_count,all_scores_replayed=True)
  checkpoint('validation_'+stage+'_physical_complete',**totals[stage])
 save('PHYSICAL_AND_BFS.json',dict(totals=totals,BFS=bfs_receipts,blocks=16,all_pass=True))
 # Eight balanced whole trial objects, all present cells and source draws.
 candidates=[];langcount=collections.Counter()
 for t,i in replay_candidates:
  lang='en' if i%2==0 else 'fi'
  if langcount[lang]<4:candidates.append((t,i));langcount[lang]+=1
 keys={x['trial']:x for x in rows(G/'main/keys.jsonl')};saved_sources={(x['trial'],x['w']):x for x in rows(G/'main/sources.jsonl') if x['trial'] in {t for t,i in candidates}};saved_packets={(q['trial'],q['id']):q for q in rows(G/'main/packets.jsonl') if q['trial'] in {t for t,i in candidates}}
 receipts=[]
 # Rebuild keys from seeds with the permitted constructors as well, not saved-key substitution.
 jobfile=G/'replay_key_jobs.json';jobfile.write_text(canon([dict(trial=t,index=i,A=len(S.book_for(i)['alphabet'])) for t,i in candidates]));out=G/'replayed_keys.jsonl'
 W.run_child(['node','--report-on-fatalerror','--report-directory='+str(G/'tmp'),str(D/'keys759.cjs'),str(jobfile),str(out),str(G/'replay_key_pins.json')],'seed_replay_keys');newkeys={x['trial']:x for x in rows(out)}
 for t,i in candidates:
  assert canon(newkeys[t])==canon(keys[t]);sources={}
  for w in sorted({w for tt,w in saved_sources if tt==t}):sources[w]=S.generate(t,i,w);assert canon(sources[w])==canon(saved_sources[t,w])
  rebuilt={}
  for (tt,arm),q in saved_packets.items():
   if tt!=t or q['control']:continue
   z=W.packet(sources[q['w']],newkeys[t]['keys'][q['machine']],arm,'main');assert canon(z)==canon(q);rebuilt[arm]=z;receipts.append(dict(trial=t,id=arm,hash=digest(z)))
  for arm,q in rebuilt.items():
   if (t,arm+'_NULL') in saved_packets:assert canon(W.null_packet(q))==canon(saved_packets[t,arm+'_NULL'])
 save('SEED_REPLAY.json',dict(trials=8,languages=dict(langcount),objects=len(receipts),hashes=receipts,all_pass=True));checkpoint('validation_seed_replay_complete')
 # Rebuild every table and the same2000 resamples in brand-new owned empty storage.
 empty=G/'empty_rebuild';empty.mkdir(exist_ok=False);rebuilt=[]
 for stage in ['pilot','main']:
  rs=list(rows(G/stage/'rows.jsonl'));z=V.tables(rs);b=V.bootstrap(rs);assert canon(z)==canon(read(D/(stage.upper()+'_TABLES.json')));assert canon(b)==canon(read(D/(stage.upper()+'_BOOTSTRAP.json')))
  (empty/(stage+'_tables.json')).write_text(canon(z));(empty/(stage+'_bootstrap.json')).write_text(canon(b));rebuilt.append(dict(stage=stage,tables=digest(z),bootstrap=digest(b),resamples=2000))
  if stage=='main':labels=V.finalizer(z);assert labels==read(D/'FINAL_LABEL.json');assert V.renderer(z,labels)==(D/'MAIN_TABLES.md').read_text()
 # Source summaries and saved audit summaries are independently regenerated from sealed serialized values.
 save('EMPTY_REBUILD.json',dict(all_pass=True,cohorts=rebuilt,renderer_identical=True,canonical_JSON_identical=True))
 freeze=read(D/'SCIENCE_FREEZE.json');checks={name:hashlib.sha256((D/name).read_bytes()).hexdigest()==v['sha256'] for name,v in freeze['code'].items()};assert all(checks.values()),checks
 save('FROZEN_CODE_AUDIT.json',dict(all_pass=True,checks=checks));checkpoint('validation_complete')


def extra_rebuild():
 late_names=["CROSS_NULL_COMMON_BANDS.json","FULL_CLASS_HISTOGRAMS.json"];late_before={n:read(D/n) for n in late_names}
 cross_null_bands();full_histograms()
 for name in late_names:
  current=read(D/name);assert canon(late_before[name])==canon(current);(G/"empty_rebuild"/name).write_text(canon(current))
 checkpoint('supplementary_rebuild_start');R.native()
 # Stage4 is report-only; a second fresh file read must produce identical values.
 names=['PROSE_EVENTS.json','MAP_EVENT_COMPARISON.json'];before={n:read(D/n) for n in names};stage4();assert all(canon(before[n])==canon(read(D/n)) for n in names)
 # Rebuild all source summaries from sealed source-control objects and read-only saved sources.
 own=list(rows(G/'source_controls.jsonl'));diag=[dict(w=s['w'],index=s['index'],language=s['language'],book=s['book'],**S.diagnostics(s)) for s in own];saved=[];seen=set()
 for q in rows(LANE1/'results/map_corner_confirm_20261031/generated/main/sources.jsonl'):
  s=q['source']
  if s['trial'] in seen:continue
  seen.add(s['trial']);saved.append(dict(trial=s['trial'],language=s['language'],book=s['book']['book'],**S.diagnostics(dict(pt=s['pt'],book=s['book']['book'],w=2))))
  if len(saved)==128:break
 def summarize(v):
  z={}
  for lang in ['en','fi']:
   a=[r for r in v if r['language']==lang];z[lang]=dict(n=len(a),letter_freq_mean=np.mean([r['letter_freq'] for r in a],axis=0).tolist(),order3_loglik_per_char_median=statistics.median(r['order3_loglik_per_char'] for r in a),letter_TV_median=statistics.median(r['letter_TV'] for r in a))
  return z
 expected=read(D/'SOURCE_COMPARISON.json');assert canon(expected['saved'])==canon(summarize(saved))
 for w in [0,1,2,3,4]:assert canon(expected['fresh'][str(w)])==canon(summarize([r for r in diag if r['w']==w]))
 # Recompute the2000-cohort whole-rule power through exactly the frozen production finalizer.
 power=read(D/'POWER.json');W.compute_power(read(D/'MAIN_ALLOCATION.json'));assert canon(power)==canon(read(D/'POWER.json'))
 # Every selected saved score, including all55 positives, is independently recounted a second time.
 saved_recounts={(r['trial'],r['id']):r for r in rows(G/'saved_recount.jsonl')};count=0
 for q in rows(LANE1/'results/map_corner_confirm_20261031/generated/main/packets.jsonl'):
  key=q['trial'],q['id']
  if key not in saved_recounts:continue
  r=dict(trial=q['trial'],id=q['id'],**R.score(q['S']));assert canon(r)==canon(saved_recounts[key]);count+=1
 save('SUPPLEMENTARY_REBUILD.json',dict(status='LATE_DESCRIPTIVE',all_pass=True,source_summaries=True,Stage4_tables=True,power_cohorts=2000,saved_recounts=count))
 checkpoint('supplementary_rebuild_complete')

def report():
 checkpoint('delivery_report_start');z=read(D/'MAIN_TABLES.json');labels=read(D/'FINAL_LABEL.json');power=read(D/'POWER.json');pilot=read(D/'INSTRUMENT.json');source=read(D/'SOURCE_COMPARISON.json');events=read(D/'PROSE_EVENTS.json');mp=read(D/'MAP_EVENT_COMPARISON.json');v=read(D/'PHYSICAL_AND_BFS.json')
 # Task-local setup/accounting details, with no invented CPU measurements.
 repairs=dict(preblock_wrong_scope=[dict(stage='Stage0 screen reducer',issue='Initial SITES w0/w4 summary pooled report-only PERMUTED packets',correction='SITES-only filter; all source/cipher/counter measurements identical; no752 fault; no draws existed',receipt='SCREEN_READING_CORRECTED.json')],preblock_no_value=[dict(issue='Watchdog command generated a target variable inside child code instead of serializing its path',correction='Serialize exact target path before launch; no values'),dict(issue='Unmatched-null fixture exposed missing hard cardinality assertion in join',correction='Reject unmatched null trials; fixture rerun before firstStage2 block')],bookkeeping=[dict(issue='Integer class-histogram keys compare in numeric order before serialization and string order after',correction='Use JSON string keys at graph output; all histogram counts identical'),dict(issue='Two sed edit commands rejected malformed append syntax',correction='Direct awk/perl task-local edits; no scientific value produced')],post_stage2_no_value=[],post_stage2_wrong_value=[read(D/"CONTROL_REPAIR_1.json")],formatting=[read(D/"REPORT_ENCODING_REPAIR.json")],post_stage2_counts=dict(no_value=0,wrong_value=1,formatting=1),total_conservative_logic_corrections=2)
 save('REPAIRS.json',repairs)
 startup=[dict(event='STARTUP_STALL',phase='setup',helper='apply_patch tool session7',cpu_seconds=None,wall_seconds=None,values_produced=False,qualification='Unmeasured tool helper produced no file; tool session terminated. The90second/CPU test could not be certified.'),dict(event='STARTUP_STALL',phase='setup',helper='first zsh Python inspect session21792',cpu_seconds=None,wall_seconds=None,values_produced=False,qualification='Interrupted early via own tool session; ps CPU query sandbox-denied. This was a watchdog-policy deviation, not a measured<1CPU/90s stall.')]
 if (D/'WATCHDOG.jsonl').exists():startup+=list(rows(D/'WATCHDOG.jsonl'))
 save('STARTUP_STALLS.json',dict(rows=startup,logged_startup_stalls=sum(x['event']=='STARTUP_STALL' for x in startup),qualified_low_CPU_at90s=sum(x['event']=='STARTUP_STALL' and x.get('cpu',2)<1 for x in startup),no_value_interruptions=2,qualification='Two initial setup interruptions lack certified CPU/wall measurements; no zero scientific outcomes substituted. All subsequent study children use direct-child proc_pid_rusage90s watchdog, at most2 relaunches.'))
 save('ENVIRONMENT_DEVIATIONS.json',dict(deviations=['Initial apply_patch and zsh launch interruptions were not90s/CPU-certified; seeSTARTUP_STALLS.','One short compiler invocation overlapped the serial Stage1 source-control process while adding the null helper; strict one-active-worker scheduling was not maintained during that setup compilation. No cipher-study block existed.','A schema/head read of756 EVENTS occurred before the own prose event table; no event-counter or gate change followed, and the actual summary comparison was later.'],subsequent_numerical_work='One serial numerical worker, runtime thread caps1; supervisor sleeps. Node constructors run while Python waits; no other-lane intervention.'))
 ideas=[dict(rank=1,task='Decompose saved CM discordances within book and source-class-size strata to check whether the own-dial edge varies across the fixed prior.',minutes=15,plausibility=.8,score=3.2),dict(rank=2,task='Derive the17–32 distinct-event return deficit of the frozen machines from their saved relative states, without new source or key fitting.',minutes=30,plausibility=.65,score=1.3),dict(rank=3,task='Freeze a leave-one-public-book-out replication of the same source and machine laws to test transport across books.',minutes=60,plausibility=.6,score=.6)]
 save('UNBUILT_IDEAS.json',ideas)
 fmt=lambda x:f"{x['median']:.6g} [{x['median95'][0]:.6g}, {x['median95'][1]:.6g}]" if x['median'] is not None else 'undefined'
 statlines=[]
 for arm in V.ARMS:
  g=z['groups'][arm+'/all'];e=g['events'];statlines.append('|'+arm+'|'+str(g['n'])+'|'+str(e['joint']['count'])+' '+str(e['joint']['exact95'])+'|'+str(e['CM']['count'])+' '+str(e['CM']['exact95'])+'|'+str(e['CM_E']['count'])+'|'+str(e['NOBIN']['count'])+'|')
 text=[]
 text.append('# Independent map-corner and own-dial red team — step759, lane2\n')
 text.append('No readable unknown Eye text appeared or was sought. **'+labels['replication']+'; '+labels['own_dial']+'.** Synthetic supplied-key forward work only. No raw Eye read/hash, fit, solver, new machine/source law/placement, recovery-gate credit, key-bit removal or cipher SIGNAL. All findings remain conditional on the published map and83 return sites being plaintext equalities. The lead alone applies the frozen scoreboard rule, after review, with no second reversal if another lead-reviewed study already reversed752. No shared ledger, map, README or AGENTS file was edited.\n')
 text.append('Start2026-10-31T03:54:14Z; four-hour UTC-as-awake cap on the owner-described never-sleeping Mac; final25minutes reserved. Scientific main uses one serial numerical worker with thread caps1 and sleeps in watchdog supervision. The absolute Python runs with-I-S-B through unchanged boot754 from non-login bash pipes. The two initial unmeasured startup interruptions and the short Stage1 compiler overlap are disclosed in[environment deviations](../results/map_corner_redteam_20261031/ENVIRONMENT_DEVIATIONS.json); strict scheduling/watchdog compliance is qualified accordingly. No package installation, external fetch, external post/contact, game/save/login, other-process intervention, setting change or power/event-log access occurred.\n')
 text.append('The first full saved comparison was sealed before consulting authored747/750/752/756 code. The explicit exception reuses only SHA25668a15a941a77df7c… core751.cpp discover/algebra; no751 reducer, encoder or graph is imported. Byte-pinned machine74078399134ac6accf3… and its constructor dependencies supply only K0/R63 keys. The new closure, source generator, encoder, inverse-location decoder, returns, graph, event counter, reducers and finalizer are task-owned. Written-record ambiguities about SPACE boundary padding, no24 windows and the referenced null channel were resolved after that first comparison and logged in[record ambiguities](../results/map_corner_redteam_20261031/RECORD_AMBIGUITIES.json). No authored747/750/752/756 code was imported or copied.\n')
 text.append('Saved audit: **1591/1591 rows, zero discrepancies**, comprising all55 CM-positive rows (K0=1,R63=31,IRREG=22,IRREG-null=1) and1536 further rows in frozen hash order,128 per arm/language. Every CM-input scalar and component-size list matches canonical JSON. The2×2[2016,1,31,0] gives one-sidedp7.6834112406e-9; the matched R63/null comparison gives1.52587890625e-5. Thus752’s CONTEXT_FAVOURED input arithmetic survives. The permitted independent751 passage/algebra implementation is explicitly part of this result, rather than a claim that every counter was newly authored.\n')
 text.append('CM is all five floors: passages≥18,extras≥13,closures≥69(non-UNKNOWN),noncommuting≥119,triangle agreements≥25 with zero failures; zero doubles; inclusive45≤S2≤95; count bin1≤6 and bin2≥8; inclusive327≤R≤399 and100≤J≤122. No M band is added.\n')
 text.append('Readings(2)–(3) are confirmed for SITES. Reading(1)’s selection rule is confirmed, with one literal exception to every machine: FRAME_PRODUCT_c32 selectedw0; the other five arms selectedw2. w2 was chosen by medianS2 nearest66 among eligible medians≥45, not byCM. K0w1S2=51,in band40/64,map bands46/64 versus13/64 atw2; early-bin joint3/64 versus1/64; non-floorCM gates1/64 versus0/64. R63w2 has9/64 non-floor passes. Five-bin medians exactly match all supplied readings. The first own screen summary pooled the explicitly report-only PERMUTED packets atw0/w4; the corrected SITES-only receipt preserves that own scope error alongside the unchanged per-packet measurements.\n')
 text.append('Closure:83 sites retained,zero deletions,sides36/36/11,largest non-opening class13,and all16 forced within-body gap1–2 equalities reproduce. Wanted/realized ties:w0=83/83,w1=202/194,w2=308/295,w3=408/394,w4=499/478. W3 uses the same BASE-first,lexicographic-neighbor expansion and fork/no24 rejection rule. All320 fresh source controls pass a separate direct hard check.96 saved original blocks (16EN+16FI per K0/R63/IRREG) physically re-encrypt/decode byte for byte,98,592 characters.\n')
 fresh=source['fresh']['2'];old=source['saved'];text.append('The independent generator agrees with747’s stated source model and the frozen pilot tolerances, while using fresh mt19937_64 and uniform legal rejection initialization. Atw2, order3 log-likelihood/character medians fresh/saved areEN '+str(round(fresh['en']['order3_loglik_per_char_median'],6))+'/'+str(round(old['en']['order3_loglik_per_char_median'],6))+',FI '+str(round(fresh['fi']['order3_loglik_per_char_median'],6))+'/'+str(round(old['fi']['order3_loglik_per_char_median'],6))+'. Frequencies, letter-TV, plaintext equality-class R/J/M and full histograms are in[SOURCE_COMPARISON](../results/map_corner_redteam_20261031/SOURCE_COMPARISON.json). Plaintext R/J/M here means the complete imposed opening/map/site equality graph, not letter-name identity classes or ciphertext detector recovery. These report-only diagnostics make no mixing or grammatical-language claim.\n')
 text.append('All counters, joins, label branches, finalizer, renderer and cohort validator were DONE with receipts before the first block of the replacementStage2 cohort. The initial pilot and partial main were retired after one control-logic repair: the first dial mutant changed only a hash; its replacement actually chooses a dial after main on serialized rows, and the real adapter rejects it. A coincidental no-duplicate event fixture was replaced with a deterministic duplicated-node witness in the same repair cycle. Fresh pilot/main IDs759500000+/759700000+ were then frozen. Serialized fixtures reach every frozen label; real wrong consumers exercise exclusive45,one-sided map bounds,rate/count confusion,unmatched nulls,wrong-trial pairing,pilot pooling,duplicated tree events and post-main dial changes. Production reads the sealed control/repair ledger. The source/codec/null pipeline and2000 resamples replay before pilot. One post-initial-Stage2 control-logic repair was the second conservative logic correction, within the two-fix budget, and triggered complete fresh redraws; no post-replacement-Stage2 scientific logic repair occurred. One report-only UTF8 formatting repair changed no measured value. The exact initial setup and bookkeeping fixes are in[REPAIRS](../results/map_corner_redteam_20261031/REPAIRS.json).\n')
 text.append('Pilot256 paired trials plus64 own nulls per designated arm: K0w2/R63w2 S2 medians'+str(pilot['medians']['K0_w2']['S2'])+'/'+str(pilot['medians']['R_6_3_w2']['S2'])+' and first-bin'+str(pilot['medians']['K0_w2']['bin1'])+'/'+str(pilot['medians']['R_6_3_w2']['bin1'])+'; rebuild_differs='+str(pilot['rebuild_differs'])+'. Instrument wins'+str(pilot['wins'])+',losses'+str(pilot['losses'])+',p'+str(pilot['p'])+'. Binding independent whole-rule power='+str(power['binding_power'])+'; half-rates='+str(power['cohorts'][1]['power'])+'; null.001 sensitivity='+str(power['cohorts'][2]['power'])+'. The exact necessary test needs at least7 favorable discordances for strictp<.01. The owner’s planning figures reproduce:23.1936 context hits,11.5968 matched-null hits,P≥7=.9441215; half-rate=.3612294. Exact paired powers at K0w1 expected counts.8/4/8/12 are.998302/.926412/.611300/.272895. Neither pilot rare counts nor report-only tables gate allocation.\n')
 text.append('The full requested main allocation completed with no shrink. Forecast components and doubled total'+str(round(read(D/'MAIN_ALLOCATION.json')['forecast_doubled_seconds'],3))+'seconds were sealed before main. All arms/languages, each floor and CM gate, first failures,class histograms,CM overshoots againstT,and original/null common-block S2-band2×2 cells with discordantCM are in[MAIN_TABLES](../results/map_corner_redteam_20261031/MAIN_TABLES.json). Exact two-sided95% Clopper–Pearson intervals apply to event rates; scalar intervals below are distribution-free exact order-statistic median95%. The separate2000 language/book/availability-stratified whole-block bootstrap intervals are in[MAIN_BOOTSTRAP](../results/map_corner_redteam_20261031/MAIN_BOOTSTRAP.json). All intervals condition on the frozen synthetic prior, not Eye-family odds.\n')
 text.append("All nine normalized book objects match the model hashes stored with752 sources: [SOURCE_INPUT_AUDIT](../results/map_corner_redteam_20261031/SOURCE_INPUT_AUDIT.json). Singleton-inclusive class histograms and null-versus-null common-band cells are explicit LATE_DESCRIPTIVE supplements: [full histograms](../results/map_corner_redteam_20261031/FULL_CLASS_HISTOGRAMS.json), [cross-null bands](../results/map_corner_redteam_20261031/CROSS_NULL_COMMON_BANDS.json).")
 text.append("Removing both early-bin gates gives NOBIN counts R63w2=35,K0w2=43,K0w1=52; the CM edge depends on those bin criteria under this source prior. CM_E counts are34,1,9 respectively. These report-only rules supply no label or weight change.")
 text.append(V.renderer(z,labels))
 text.append('\n|Cell|n|Joint floors[exact95]|CM[exact95]|CM_E|NOBIN|\n|---|---:|---|---|---:|---:|\n'+'\n'.join(statlines)+'\n')
 text.append('\n|Comparison|Matched n|00/01/10/11|one-sided CMp|CM_E counts|NOBIN counts|\n|---|---:|---|---|---|---|')
 for a,b in [('R_6_3_w2','K0_w2'),('R_6_3_w2','R_6_3_w2_NULL'),('R_6_3_w2','K0_w1'),('K0_w1','K0_w1_NULL')]:
  c=z['comparisons'][a+':'+b+'/all'];p=c['events']['CM'];text.append('|'+a+' > '+b+'|'+str(p['n'])+'|'+str(p['cells_00_01_10_11'])+'|'+str(p['p'])+'|'+str(c['events']['CM_E']['cells_00_01_10_11'])+'|'+str(c['events']['NOBIN']['cells_00_01_10_11'])+'|')
 text.append('\nCM_E replaces both raw-bin gates with distinct-event bin1≤6 and bin2≥6; NOBIN removes both. They are strictly report-only and read by no label. Event bins compare with exposed Eye4/9/13/30/17 over50/62/148/514/1152 node-pair positions.\n')
 text.append('Report-only prose events (751 originals,independent counter):\n\n|Arm|n|Five event medians[median95]|Bin17–32 versus Eye30|\n|---|---:|---|---|')
 for arm in ['K0','R_6_3']:
  c=events['cells'][arm+'/all'];text.append('|'+arm+'|'+str(c['n'])+'|'+', '.join(fmt(x) for x in c['bins'])+'|'+fmt(c['bins'][3])+'|')
 text.append('\nOnly after sealing that prose table was the actual756 summary comparison performed on all752 originals. All medians agree: K0[11,10,13,19,18],R63[3,9,15,19,16],IRREG[3,10,15,17,14];zero event discrepancies. A schema/head read occurred earlier and is disclosed as a descriptive ordering deviation. No counter or decision changed.\n')
 text.append('Validation: every original passes independent Python label-location physical re-encryption/decode; every null replays its own2048-proposal block-label/residual-shuffle channel and inverts its occurrence transport into the legal parent. All final sources pass the separate hard check.16 balanced main trials/'+str(len(v['BFS']))+' packets match separate BFS R/J/M and declared-opening-node event counts. Eight balanced full trials regenerate all source/key/packet objects by canonical hash. Every pilot/main table,renderer and all2000 resamples rebuild in empty storage; source/event/power summaries and the1591 saved recounts also rebuild. Scientific code hashes remain frozen. Compact receipts:[physical/BFS](../results/map_corner_redteam_20261031/PHYSICAL_AND_BFS.json),[seed replay](../results/map_corner_redteam_20261031/SEED_REPLAY.json),[empty rebuild](../results/map_corner_redteam_20261031/EMPTY_REBUILD.json),[supplement](../results/map_corner_redteam_20261031/SUPPLEMENTARY_REBUILD.json).\n')
 for stage,c in v['totals'].items():text.append(stage+': '+str(c)+'\n')
 text.append('All choices were post hoc to exposed Eye statistics: this dial question,K0w1 as primary comparison,w3,CM_E margins,NOBIN,and the inherited map/sites/corner. Owner readings(1)–(3),752 tables,and756 event medians were exposed before this run. Fresh trials validate only the frozen conditional comparison; no result validates those source equalities or removes Eye key bits. No other source or machine was searched.\n')
 text.append('Unbuilt agent-only ideas, ranked by cheapness times plausibility:\n')
 for x in ideas:text.append(str(x['rank'])+'. '+x['task']+' ('+str(x['minutes'])+'minutes; subjective plausibility'+str(x['plausibility'])+'; score'+str(x['score'])+').')
 text.append('\nNEXT: '+ideas[0]['task'])
 (ROOT/'notes/MAP_CORNER_REDTEAM_20261031.md').write_text('\n\n'.join(text)+'\n')
 pending=ROOT/'notes/pending/step759_IDEAS_ROWS.md';pending.parent.mkdir(exist_ok=True)
 pending.write_text('The independent rebuild reproduced the saved corner counts and completed the fresh deck-and-reader comparison, including the alternative tie dose for the letter-dependent machine. No unknown readable text appeared; all findings remain conditional on the imposed plaintext map and return ties.\n\n|Tier1 row|Hypothesis and expected observation|Test|Result|Numerical line|\n|---|---|---|---|---|\n|759-T1-A / item818|752 corner edge survives independent measurement rebuild.|Frozen hash recount plus new closure/source/codecs/reducer.|UNCLEAR, conditional '+labels['replication']+'|1591 saved rows,0 discrepancies; '+str(z['groups']['R_6_3_w2/all']['events']['CM']['count'])+'/1536 R63w2 versus '+str(z['groups']['K0_w2/all']['events']['CM']['count'])+'/1536 K0w2.|\n|759-T1-B / item818 own dial|K0w1 may close the corner gap.|Fresh trial-paired full-size K0w1 with own null.|UNCLEAR, conditional '+labels['own_dial']+'|K0w1 '+str(z['groups']['K0_w1/all']['events']['CM']['count'])+'/1536;paired context-above p='+str(z['comparisons']['R_6_3_w2:K0_w1/all']['events']['CM']['p'])+'.|\n|759-T1-C / item819|Distinct opening-tree events reduce duplicated early raw counts.|Own event counter on751 prose and752 map packets.|UNCLEAR, descriptive|Zero756 event-median discrepancies; bin17–32 prose medians K0='+str(events['cells']['K0/all']['bins'][3]['median'])+',R63='+str(events['cells']['R_6_3/all']['bins'][3]['median'])+' versus Eye30.|\n\nReport: [MAP_CORNER_REDTEAM_20261031](../MAP_CORNER_REDTEAM_20261031.md). Lead only applies the frozen once-only752 scoreboard rule after review; no shared-ledger edit or automatic weight change here. All findings are conditional on map/sites plaintext equalities, with zero key-bit, cipher SIGNAL or recovery-gate credit.\n')
 # Compact constructor input pins, science audit and generated manifest. Bulk remains ignored.
 save('CONSTRUCTOR_PINS.json',read(G/'main/key_pins.json'))
 manifest=[]
 for p in sorted(G.rglob('*')):
  if p.is_file() and not any(x in p.parts for x in ('tmp','cache')) and p.suffix not in ('.log','.pid'):
   manifest.append(dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
 save('GENERATED_MANIFEST.json',dict(files=manifest,volatile_logs_excluded=True,total_bytes=sum(x['bytes'] for x in manifest)))
 (D/'REPRODUCE.md').write_text('Use Apple Silicon macOS, clang++17, Node, owner Python3.12 with numpy/scipy. All task temp/cache paths are generated/tmp and generated/cache. No package install or external source fetch occurred. Read-only source books and constructor closure are the named lane1 inputs;751 prose packets are the named lane3 input. Never copy those bulk trees.\n\nCompile core751.cpp and own core759.cpp into this task generated directory with clang++ -O3 -std=c++17 -dynamiclib, TMPDIR set to generated/tmp. Run stages through /Users/vycdev/eyeloop/venv/bin/python -I -S -B and unchanged results/key_selected_return_20261031/boot754.py, with marker/faulthandler first, from non-login bash pipes. The watch759.py target stages are inspect,audit,stage1,prepilot,freeze_pilot,main; watch_validation759.py targets are stage4,validate,extra_rebuild,report. Run serially and use a new task-local generated directory for an independent replay; existing packet paths deliberately refuse overwrite. Exact seed namespaces and allocations are in PROTOCOL.json; frozen code/input hashes in SCIENCE_FREEZE.json, constructor pins in CONSTRUCTOR_PINS.json. The2,000-resample and whole-rule power seeds are759090000 and759200000.\n\nDelivery: stage only this task result directory (generated ignored), notes/MAP_CORNER_REDTEAM_20261031.md, notes/pending/step759_IDEAS_ROWS.md. Run scripts/check_artifact_budget.py through the same absolute isolated bootstrap with marker/faulthandler, per-command GIT_CONFIG_COUNT settings enforcing pack.threads=1,index.threads=1,maintenance.auto=false,gc.auto=0. All direct Git commands use the same-c flags and aTTY. Do not build the shared research map.\n')
 checkpoint('delivery_report_complete',labels=labels,generated_files=len(manifest))


def finalize_measured():
 checkpoint('measured_finalization_start');allocation=read(D/'MAIN_ALLOCATION.json');rs=list(rows(G/'main/rows.jsonl'));n=allocation['n'];base=759700000
 expected={'K0_w2':n,'R_6_3_w2':n,'K0_w1':n,'R_6_3_w2_NULL':allocation['null_r'],'K0_w1_NULL':allocation['null_k']}
 if allocation['report_n']:
  for a in ['K0_w3','R_6_3_w1','R_6_3_w3']:expected[a]=allocation['report_n']
 counts=collections.Counter(r['id'] for r in rs);assert dict(counts)==expected
 for arm,nn in expected.items():
  sub=[r for r in rs if r['id']==arm];assert {r['trial'] for r in sub}==set(range(base,base+nn));assert collections.Counter(r['language'] for r in sub)=={'en':nn//2,'fi':nn//2}
 V.validate(rs,'main');controls=read(D/'CONTROL_CHECKLIST.json')['controls'];assert all(c['status']=='DONE' and (D/c['receipt']).exists() for c in controls)
 # Explicit measured final state replaces the provisional complete flag used in fixtures/power.
 # No measurement or label changes: this is a bookkeeping completion proof.
 repair_events=[read(D/"CONTROL_REPAIR_1.json"),read(D/"REPORT_ENCODING_REPAIR.json")];save('REPAIR_EVENTS.json',dict(events=repair_events,scope='post firstStage2 block;preblock records are separately disclosed'))
 instrument=read(D/'INSTRUMENT.json');power=read(D/'POWER.json');old=read(D/'FINAL_LABEL.json');state=dict(complete=dict(counts)==expected,controls_done=all(c['status']=='DONE' for c in controls),numeric_fault=read(D/'SAVED_DISCREPANCIES.json')['discrepancy_count']>0,instrument=instrument['instrument_ok'],powered=power['binding_power']>=.70,rebuild_differs=instrument['rebuild_differs'],logic_repairs=1+sum(e.get('kind')=='logic' for e in repair_events),no_value_repairs=sum(e.get('kind')=='no_value' for e in repair_events),formatting_repairs=sum(e.get('kind')=='formatting' for e in repair_events),preblock_logic_corrections=1,preblock_no_value_fixes=2)
 V.seal(state);z=V.tables(rs);new=V.finalizer(z);assert old==new;save('FINAL_LABEL.json',new);assert V.renderer(z,new)==(D/'MAIN_TABLES.md').read_text()
 save('FINAL_CONTROL_AUDIT.json',dict(state=state,expected=expected,actual=dict(counts),exact_trial_sets_and_language_quotas=True,post_stage2_repairs=repair_events,control_receipts={c['receipt']:hashlib.sha256((D/c['receipt']).read_bytes()).hexdigest() for c in controls},labels=new,provisional_labels_identical=True,completion_flag_source='actual serialized main cohort, not fixture defaults',ledger_sha256=(D/'CONTROL_LEDGER.sha256').read_text().strip()))
 checkpoint('measured_finalization_complete',labels=new)


def cross_null_bands():
 rs=list(rows(G/'main/rows.jsonl'));by={(r['trial'],r['id']):r for r in rs};out={}
 for channel,a,b in [('original','R_6_3_w2','K0_w1'),('own_null','R_6_3_w2_NULL','K0_w1_NULL')]:
  for lang in ['all','en','fi']:
   trials=sorted({t for t,i in by if i==a}&{t for t,i in by if i==b});pairs=[(by[t,a],by[t,b]) for t in trials if lang=='all' or by[t,a]['language']==lang]
   if channel=='own_null':
    for x,y in pairs:
     assert x['parent_hash']==by[x['trial'],x['id'][:-5]]['packet_hash'];assert y['parent_hash']==by[y['trial'],y['id'][:-5]]['packet_hash']
   cells={}
   for x,y in itertools.product([False,True],repeat=2):
    chosen=[(r,s) for r,s in pairs if r['gates']['S2_band']==x and s['gates']['S2_band']==y];cells[str(int(x))+str(int(y))]=dict(n=len(chosen),CM=V.paired([r['CM'] for r,s in chosen],[s['CM'] for r,s in chosen]))
   out[channel+'/'+lang]=dict(n=len(pairs),cells=cells)
 save('CROSS_NULL_COMMON_BANDS.json',dict(status='LATE_DESCRIPTIVE',gate_input=False,comparisons=out));checkpoint('cross_null_bands_complete')


def budget():
 import runpy,contextlib,io
 # Per-invocation Git configuration also covers the metadata-only budget helper's children.
 os.environ.update(GIT_CONFIG_COUNT='4',GIT_CONFIG_KEY_0='pack.threads',GIT_CONFIG_VALUE_0='1',GIT_CONFIG_KEY_1='index.threads',GIT_CONFIG_VALUE_1='1',GIT_CONFIG_KEY_2='maintenance.auto',GIT_CONFIG_VALUE_2='false',GIT_CONFIG_KEY_3='gc.auto',GIT_CONFIG_VALUE_3='0')
 module=runpy.run_path(str(ROOT/'scripts/check_artifact_budget.py'),run_name='budget759_module');output=io.StringIO()
 with contextlib.redirect_stdout(output):code=module['main']()
 print(output.getvalue(),flush=True);assert code==0;save('DELIVERY_CHECKS.json',dict(artifact_budget_exit=code,artifact_budget_output=output.getvalue(),shared_ledger_edits=False,research_map_build='NOT_RUN:lane1 owns it',git_per_command_config=dict(pack_threads=1,index_threads=1,maintenance_auto=False,gc_auto=0),clock=checkpoint('artifact_budget_pass')))


def full_histograms():
 rs=list(rows(G/'main/rows.jsonl'));out={}
 for arm in sorted({r['id'] for r in rs}):
  for lang in ['all','en','fi']:
   sub=[r for r in rs if r['id']==arm and (lang=='all' or r['language']==lang)];sizes=sorted({1}|{int(k) for r in sub for k in r['class_histogram']})
   out[arm+'/'+lang]=dict(n=len(sub),histogram={str(k):V.describe([1027-r['R'] if k==1 else r['class_histogram'].get(str(k),0) for r in sub]) for k in sizes})
 save('FULL_CLASS_HISTOGRAMS.json',dict(status='LATE_DESCRIPTIVE',gate_input=False,cells=out));checkpoint('full_histograms_complete')


def source_inputs():
 expected={}
 for q in rows(LANE1/'results/map_corner_confirm_20261031/generated/main/sources.jsonl'):
  s=q['source'];expected[s['book']['book']]=s['model_hash']
  if len(expected)==9:break
 checks=[]
 for b in S.books():
  obj=dict(book=b['book'],alphabet=b['alphabet'],text=b['text']);actual=digest(obj);assert actual==expected[b['book']],b['book']
  checks.append(dict(book=b['book'],language=b['language'],normalized_model_hash=actual,expected_752_model_hash=expected[b['book']],public_path=b['path'],public_file_sha256=b['sha256'],text_length=len(b['text'])))
 save('SOURCE_INPUT_AUDIT.json',dict(status='DESCRIPTIVE_BYTE_AUDIT',all_pass=True,source_path_frozen_before_draws=True,byte_audit_time='aftermain',books=checks,normalized_bundle_sha256=hashlib.sha256((LANE1/'results/eye_map_source_20261030/generated/books.json').read_bytes()).hexdigest(),copied_bulk=False));checkpoint('source_input_audit_complete')


def postmain():
 source_inputs();cross_null_bands();full_histograms();z=read(D/'MAIN_TABLES.json')
 for name,c in z['comparisons'].items():
  if name.endswith('/all'):print('EXACT_TEST',name,canon(c['events']['CM']),flush=True)
 e=read(D/'PROSE_EVENTS.json')
 for arm in ['K0','R_6_3']:print('PROSE_EVENTS',arm,[b['median'] for b in e['cells'][arm+'/all']['bins']],flush=True)
 validate()


def final_pins():
 import scipy
 save("RUNTIME.json",dict(python=sys.version,executable=sys.executable,numpy=np.__version__,scipy=scipy.__version__,platform=list(os.uname()),numerical_threads=1,compiler_command="clang++ -O3 -std=c++17 -dynamiclib",node_constructor_pins="CONSTRUCTOR_PINS.json"))
 pins=[]
 for suffix in ['*.py','*.cpp','*.cjs']:
  for path in sorted(D.glob(suffix)):pins.append(dict(path=path.name,bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
 save('FINAL_CODE_PINS.json',dict(files=pins,verdict_science_audit='FROZEN_CODE_AUDIT.json',helper_scope='postmain validation/report code; no code changes after pin'))
 # Clock envelopes conservatively include the retired attempt and repair time.
 clocks=list(rows(D/'CLOCK.jsonl'))
 def first(s):return min(x['charged_awake_seconds'] for x in clocks if x['stage']==s)
 def last(s):return max(x['charged_awake_seconds'] for x in clocks if x['stage']==s)
 spans=dict(stage0=last('stage0_complete'),stage1=last('stage1_controls_complete')-first('stage1_start'),stage2=last('stage2_complete')-first('stage2_start'),stage3=last('stage3_complete')-first('stage3_start'),stage4=last('stage4_complete')-first('stage4_start'))
 limits=dict(stage0=1800,stage1=3300,stage2=1200,stage3=5400,stage4=900)
 assert all(spans[k]<limits[k] for k in spans),spans
 save('STAGE_BUDGET_AUDIT.json',dict(conservative_outer_envelopes_seconds=spans,limits_seconds=limits,all_pass=True,entire_run_cap=14400,delivery_reserve=1500,clock=checkpoint('delivery_code_pins_complete')))


def repair_report_encoding():
 p=D/'validate759.py';before=p.read_bytes();text=before.decode('utf8');out=[];buf=bytearray()
 for ch in text:
  if ord(ch)<=255:buf.append(ord(ch))
  else:
   out.append(bytes(buf).decode('utf8'));buf.clear();out.append(ch)
 out.append(bytes(buf).decode('utf8'));fixed=''.join(out);p.write_text(fixed)
 save('REPORT_ENCODING_REPAIR.json',dict(kind='formatting',post_first_stage2=True,values_changed=False,before_sha256=hashlib.sha256(before).hexdigest(),after_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),reason='Perl wide-character narrative edit double-encoded existing non-ASCII report strings before first report output; restore UTF8. All frozen science files and measured values unchanged.'))
 print('REPORT_ENCODING_REPAIRED',flush=True)


def budget_verify():
 import runpy
 os.environ.update(GIT_CONFIG_COUNT='4',GIT_CONFIG_KEY_0='pack.threads',GIT_CONFIG_VALUE_0='1',GIT_CONFIG_KEY_1='index.threads',GIT_CONFIG_VALUE_1='1',GIT_CONFIG_KEY_2='maintenance.auto',GIT_CONFIG_VALUE_2='false',GIT_CONFIG_KEY_3='gc.auto',GIT_CONFIG_VALUE_3='0')
 code=runpy.run_path(str(ROOT/'scripts/check_artifact_budget.py'),run_name='final_budget759')['main']();assert code==0

if __name__=='__main__':globals()[sys.argv[1]]()
