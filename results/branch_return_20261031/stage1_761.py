print('STAGE1_ENTRY761',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common761 import *
t0=time.monotonic();clock('stage1_before');assert load(P/'CONTROL_READY_SEAL.json')['status']=='PASS'
# Saved packets are streamed once. Only derived rows and same-language LOW key pools are retained.
rows=[];low=collections.defaultdict(list);chosen=[];cnt=collections.Counter();cache={};source_rows={}
with(G/'saved_rows.jsonl').open('w')as out:
 for p in stream(ROOT/'results/flat_arm_redteam_20261030/generated/main/packets.jsonl'):
  if p['control']or p['id']not in('K0','K0_LOW','R_6_3'):continue
  p['arm']=p['id'];t=p['trial']
  if t not in cache:cache[t]=windows(p['pt'])
  ws=cache[t];r=packet_row(p);r['windows']={};r['profile']=profile(p['S']);r['profile_without_pairs']=profile(p['S'],exclude=True)
  for rel in('same','cross'):
   hs=[h for h in ws if h['cross']==(rel=='cross')]
   r['windows'][rel]={}
   for tag,lo,hi in [('all',24,10000),('24-27',24,27),('28-35',28,35),('36+',36,10000)]:
    hh=[h for h in hs if lo<=h['length']<=hi];r['windows'][rel][tag]=dict(total=len(hh),detected=sum(detected(h,p['H'])for h in hh),entire=sum(detected(h,p['H'],True)for h in hh))
  true_in=sum(not h['cross']for h in ws);det=[h for h in ws if detected(h,p['H'])];r['true_within_share']=true_in/len(ws)if ws else None;r['detected_within_share']=sum(not h['cross']for h in det)/len(det)if det else None
  source_rows[t]=dict(trial=t,language=p['language'],true_windows=len(ws),same_true_windows=true_in,true_share=r['true_within_share'])
  if p['arm']=='K0_LOW':low[p['language']].append(dict(saved_trial=t,key=p['key'],key_hash=objsha(p['key'])))
  if p['arm']=='K0'and cnt[p['language']]<128:chosen.append(p);cnt[p['language']]+=1
  rows.append(r);out.write(json.dumps(r,separators=(',',':'))+'\n')
  if len(rows)%384==0:print(json.dumps(dict(saved_rows=len(rows),seconds=time.monotonic()-t0)),flush=True)
save('low_keys.json',low,G)
# Exact order-statistic confidence intervals use whole trials; empty relation trials are explicit.
report={};outside=[]
for arm in('K0','K0_LOW','R_6_3'):
 v=[r for r in rows if r['arm']==arm];z=dict(n=len(v),by_length={})
 for tag in('all','24-27','28-35','36+'):
  def shares(rel):return [r['windows'][rel][tag]['detected']/r['windows'][rel][tag]['total']if r['windows'][rel][tag]['total']else None for r in v]
  a,b=shares('same'),shares('cross');gap=describe([x-y if x is not None and y is not None else None for x,y in zip(a,b)])
  z['by_length'][tag]=dict(same_detection_share=describe(a),cross_detection_share=describe(b),same_minus_cross=gap,counts={rel:dict(total=sum(r['windows'][rel][tag]['total']for r in v),detected=sum(r['windows'][rel][tag]['detected']for r in v),entire=sum(r['windows'][rel][tag]['entire']for r in v))for rel in('same','cross')})
 z['true_within_share']=describe([r['true_within_share']for r in v]);z['detected_within_share']=describe([r['detected_within_share']for r in v]);z['Eye_1.0_midrank']=(sum(r['detected_within_share']<1 for r in v if r['detected_within_share']is not None)+.5*sum(r['detected_within_share']==1 for r in v))/sum(r['detected_within_share']is not None for r in v)
 ci=z['by_length']['all']['same_minus_cross']['median95'];z['blind']=ci is not None and all(x is not None for x in ci)and ci[0]>=-.10 and ci[1]<=.10
 if not z['blind']:outside.append(arm)
 report[arm]=z
save('MACHINE_BLIND.json',dict(status='REPORT_ONLY',label='MACHINE_BLIND'if not outside else'NONBLIND:'+','.join(outside),outside=outside,arms=report,definition='Maximal true cross-body equal windows>=24 after each protected opening. Detected iff canonical isomorph passage at same offset overlaps>=24; entire-window coverage also printed. Exact95 distribution-free order-statistic intervals for whole-trial median shares and paired gap; no site independence. Undefined relation trials excluded explicitly.'))
# True TB3 structure: probability all k placements fall inside, conditional on each source's own share.
# Independent placements is an arithmetic illustration, not a model for dependent map segments.
selected_trials={p['trial']for p in chosen};ss=[source_rows[t]for t in sorted(selected_trials)]
save('PAIR_PLACEMENT_ARITHMETIC.json',dict(status='REPORT_ONLY',uniform_pairs=dict(same=9,total=36,k4=(9/36)**4,k10=(9/36)**10),TB3_true_structure={str(k):dict(n=len(ss),conditional_probability=describe([r['true_share']**k if r['true_share']is not None else None for r in ss]),pooled_probability=(sum(r['same_true_windows']for r in ss)/sum(r['true_windows']for r in ss))**k)for k in(4,10)},selected_trials=sorted(selected_trials),source_fact='The long detected copies all fall within two opening subtrees; this is concentration of shared material in the published map, without a machine explanation.'))
profile_table={}
for arm in('K0','K0_LOW','R_6_3'):
 v=[r for r in rows if r['arm']==arm];profile_table[arm]={}
 for scope in('profile','profile_without_pairs'):
  profile_table[arm][scope]={f:dict(events=describe([r[scope][f]['events']for r in v]),positions=v[0][scope][f]['positions'],rate83=describe([r[scope][f]['rate83']for r in v]))for f in('24','20','9','5','2')}
 profile_table[arm]['two_named_pairs_share']=describe([(sum(r['profile'][f]['events']-r['profile_without_pairs'][f]['events']for f in('24','20','9','5','2'))/sum(r['profile'][f]['events']for f in('24','20','9','5','2')))if sum(r['profile'][f]['events']for f in('24','20','9','5','2'))else None for r in v])
eye=load(P/'EYE_RECOUNT.json');profile_table['Eye']=dict(profile=eye['profile'],profile_without_pairs=eye['profile_without_pairs'])
save('FORK_DEPTH_PROFILE.json',dict(status='REPORT_ONLY',arms=profile_table))
# Same256 K0 rows as757, canonical closure-implied cross-body windows>=24.
canonical=[]
for p in chosen:
 u=V.graph(V.edges(p['H']));codes=[[u.root(OFF[i]+t)for t in range(L[i])]for i in range(9)];ww=windows(codes);share=sum(not h['cross']for h in ww)/len(ww)if ww else 0;canonical.append(dict(trial=p['trial'],language=p['language'],within_share=share,windows=len(ww)))
orig=load(ROOT/'results/whole_window_source_20261031/MAP_ORDINARY_FINAL.json')['comparison']['all']['within_subtree_share'];vals=[r['within_share']for r in canonical];assert statistics.median(vals)==orig['median']
save('TB3_CANONICAL_ARITHMETIC.json',dict(status='REPORT_ONLY',n=len(canonical),same_selected_trials_as757=True,within_share=describe(vals),reference757=orig,Eye_1_midrank=(sum(x<1 for x in vals)+.5*sum(x==1 for x in vals))/len(vals),independent_segment_illustrations={str(k):describe([x**k for x in vals])for k in(4,10)},qualification='Actual row-specific TB3 sharing and opening structure, not9/36 uniform pair sampling. k powers assume independent segment placement conditional on the trial; dependent repeats invalidate interpreting them as an Eye p value.'))
checkpoint('stage1',t0,status='PASS',saved_packets=len(rows),low_key_pools={k:len(v)for k,v in low.items()},MACHINE_BLIND=not outside)
