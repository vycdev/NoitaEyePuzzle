from common import *
import shape,onset,independent as V
from scipy.stats import mannwhitneyu

def verify():
 p=read('protocol.json');assert pin(OUT/'protocol.json')['sha256']==(OUT/'protocol.sha256').read_text().strip()
 for x in p['pins']:assert pin(x['path'])==x,x['path']
 return p

def region(s):return s['S2']>0 and s['shape']<=shape.REGION
def corner(s):return s['b']>=110.904 and s['S2']<=66
def triple(s):return corner(s) and s['C6']>=32.5091324
def oc(s):return triple(s) and s['E8'] is not None and s['E8']<=.227

def cell(a):
 C=card();ca=C.summarize(a)
 bins=[sum(s['bins'][k] for s in a) for k in range(5)]
 opp=[sum(sum(s['opportunities'][lo:hi]) for s in a) for lo,hi in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
 z=dict(n=len(a),corner=sum(corner(s) for s in a),triple=sum(triple(s) for s in a),onset_corner=sum(oc(s) for s in a),onset_shape=sum(oc(s) and region(s) for s in a),shape_hits=sum(region(s) for s in a),card=ca,
 S2=dist([s['S2'] for s in a],66),C6=dist([s['C6'] for s in a],32.5091324),b=dist([s['b'] for s in a],110.9041095890411),E8=dist([s['E8'] for s in a],15/66),shape=dist([s['shape'] for s in a],shape.EYE['shape']),bins=bins,bin_opportunities=opp,bin_rates=[c/n if n else None for c,n in zip(bins,opp)],guards=sum(s['guards'] for s in a))
 z['structure_pass']=all(x['pass'] is True for x in ca['structure'].values()) and ca['doubles']==0
 z['JOINT']=ca['pass'] and z['S2']['inside']
 return z

def strata(a):
 z=cell(a);z['per_language']={l:cell([s for s in a if s['language']==l]) for l in ['en','fi']};return z

def check_saved():
 verify();clock('Stage2 before saved D66/reference controls')
 assert pin(OUT/'shape.py')=={**pin(ROOT/'results/tc_lag_profile_20261029/shape.py'),'path':str(OUT/'shape.py')}
 assert shape.fixtures()==read('D66_HAND_FIXTURE.json')
 old=ROOT/'results/tc_late_onset_20261029';mf=json.loads((old/'GENERATED_MANIFEST.json').read_text());auth=[]
 for name in ['confirm_packets.jsonl','confirm_scores.jsonl']:
  actual=pin(old/'generated'/name);assert actual==next(x for x in mf['files'] if Path(x['path']).name==name);auth.append(actual)
 step140=ROOT/'results/tc_lag_profile_20261029';p=step140/'generated/saved_shape_scores.jsonl';m=json.loads((step140/'GENERATED_MANIFEST.json').read_text());actual=pin(p);assert actual==next(x for x in m['files'] if Path(x['path']).name==p.name);auth.append(actual)
 scores=[s for s in rows(p) if s['id']=='TB3'];assert len(scores)==256
 ref={(s['id'],s['trial']):s for s in rows(old/'generated/confirm_scores.jsonl')};qs=[q for q in rows(old/'generated/confirm_packets.jsonl') if q['id']=='TB3'][:8];C=card();checks=[];maxerr=0.
 for q in qs:
  s=ref[q['id'],q['trial']];o=onset.recount(q['S']);lag,opp=V.independent_lags(q['S']);assert lag==o['lag_counts']==s['lag_counts'];assert opp==o['opportunities']==s['opportunities'];ca=C.score(q)[0]
  for k,v in ca.items():
   if isinstance(v,float):assert abs(v-s[k])<1e-9
   else:assert v==s[k]
  sh=shape.from_lags(lag,opp);expected=next(z for z in scores if z['trial']==q['trial']);assert sh['shape']==expected['shape'];err=abs(V.expected_deviance(o['bins'],[144,144,288,576,1152])-sh['shape']);assert err<1e-9;maxerr=max(maxerr,err)
  k={**q['key'],'id':'BASE'};assert [V.physical(k,a)[0] for a in q['S']]==q['pt'];checks.append(dict(trial=q['trial'],all64lags=True,all_card_fields=True,physical_decode=True,shape=sh['shape']))
 hands=[]
 for ID in ENCODERS:
  h=read('HAND_'+ID+'.json');out,g,states=V.physical(h['key'],h['input'],False);assert (out,g,states)==(h['output'],h['guards'],h['states']);assert V.physical(h['key'],h['output'])[0]==h['input'];hands.append(dict(id=ID,ticks=len(out),all_preemission_states=True,output=out,guards=g))
 save('SAVED_CHECKS.json',dict(status='PASS',unchanged_D66_bytes=True,hand_D66=True,encoder_hands=hands,saved_packets=checks,max_shape_error=maxerr,authenticated=auth,TB3=strata(scores)))
 clock('Stage2 saved controls complete checkpoint')

def generate(stage,base,arms,n):
 clock(stage+' before generation');verify()
 jobs=[dict(id=a,trial=t,control=c,stage=stage) for t in balanced(base,n) for a in arms for c in [False,True]]
 src=GEN/(stage+'_jobs.json');dst=GEN/(stage+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n');remaining=min(3600,CAP-clock(stage+' before worker')-600)
 node(['draw',src,dst,time.time()+remaining],stage+'.log',remaining);clock(stage+' generation checkpoint');return rows(dst)

def score(stage,qs):
 clock(stage+' before score');C=card();ss=[]
 with (GEN/(stage+'_scores.jsonl')).open('x') as f:
  for i,q in enumerate(qs):
   s=C.score(q)[0];o=onset.recount(q['S']);assert o['S2']==q['values']['S2'];sh=shape.from_lags(o['lag_counts'],o['opportunities'])
   s.update({k:q[k] for k in ['id','trial','control','book','language']});s.update({k:o[k] for k in ['S2','E8','P8','median_onset','pairs_with_returns','lag_counts','opportunities','bins']});s.update({k:sh[k] for k in ['shape','R_early','R_flat']});s.update(C6=q['values']['C6'],guards=sum(x['guards'] for x in q['trace']))
   ss.append(s);f.write(json.dumps(s)+'\n')
   if(i+1)%32==0:clock(stage+' score checkpoint '+str(i+1))
 clock(stage+' score complete checkpoint');return ss

def summarize(ss,arms):
 return {a:strata([s for s in ss if s['id']==a and not s['control']]) for a in arms},{a:strata([s for s in ss if s['id']==a and s['control']]) for a in arms}

def pilot():
 verify();assert read('SAVED_CHECKS.json')['status']=='PASS';clock('Stage3 before binding pilot32')
 ss=score('pilot',generate('pilot',148020000,ENCODERS,32));cells,nulls=summarize(ss,ENCODERS)
 baseline=[s['shape'] for s in rows(ROOT/'results/tc_lag_profile_20261029/generated/saved_shape_scores.jsonl') if s['id']=='TB3'];tests={};passed=[]
 for a in ENCODERS:
  orig=[s['shape'] for s in ss if s['id']==a and not s['control']];shuf=[s['shape'] for s in ss if s['id']==a and s['control']]
  r=mannwhitneyu(orig,baseline,alternative='less',method='asymptotic',use_continuity=True);t=dict(U=float(r.statistic),p=float(r.pvalue),shape_pass=bool(r.pvalue<.01),structure_pass=cells[a]['structure_pass'],doubles=cells[a]['card']['doubles'])
  nr=mannwhitneyu(orig,shuf,alternative='two-sided',method='asymptotic',use_continuity=True);t['key_shuffle_diagnostic_p']=float(nr.pvalue);t['pass']=t['shape_pass'] and t['structure_pass'] and t['doubles']==0
  tests[a]=t
  if t['pass']:passed.append(a)
 selected=sorted(passed,key=lambda a:(tests[a]['p'],-cells[a]['onset_shape'],-cells[a]['triple'],ENCODERS.index(a)))[:3]
 save('PILOT.json',dict(status='COMPLETE',cells=cells,key_shuffled_controls=nulls,tests=tests,passed=passed,screen_selected=selected,unselected_passing=[a for a in passed if a not in selected]))
 clock('Stage3 binding pilot checkpoint '+str(selected))

def screen():
 clock('Stage4 before screen128');arms=read('PILOT.json')['screen_selected']
 if not arms:save('SCREEN.json',dict(status='NOT_RUN binding pilot stop',cells={},selected=[]));clock('Stage4 screen not run checkpoint');return
 ss=score('screen',generate('screen',148100000,arms,128));cells,nulls=summarize(ss,arms)
 selected=sorted(arms,key=lambda a:(-cells[a]['onset_shape'],-cells[a]['triple'],ENCODERS.index(a)))[:1]
 save('SCREEN.json',dict(status='COMPLETE',cells=cells,key_shuffled_controls=nulls,selected=selected));clock('Stage4 screen checkpoint '+str(selected))

def confirm():
 clock('Stage5 before confirm256');arms=read('SCREEN.json')['selected'];cells={};nulls={}
 if arms:
  ss=score('confirm',generate('confirm',148200000,arms,256));cells,nulls=summarize(ss,arms)
  for a,z in cells.items():z['reading']='SHAPE LEAD' if z['onset_shape']>=5 and z['JOINT'] and z['structure_pass'] else 'WEAK' if z['shape_hits']>=5 and (z['triple']<5 or not z['JOINT'] or not z['structure_pass']) else 'NONE'
 reading='SHAPE LEAD' if any(z['reading']=='SHAPE LEAD' for z in cells.values()) else 'WEAK' if any(z['reading']=='WEAK' for z in cells.values()) else 'NONE'
 save('CONFIRM.json',dict(status='COMPLETE' if arms else 'NOT_RUN binding pilot stop',cells=cells,key_shuffled_controls=nulls,reading=reading));clock('Stage5 confirm checkpoint '+reading)

def validate():
 verify();clock('Stage6 before independent validation');C=card();checks=[];total=0;replay=[];allpairs=[];maxerr=0
 for stage in ['pilot','screen','confirm']:
  path=GEN/(stage+'_packets.jsonl')
  if not path.exists():continue
  qs=rows(path);total+=len(qs);ss={(s['id'],s['trial'],s['control']):s for s in rows(GEN/(stage+'_scores.jsonl'))}
  for q in qs:
   assert list(map(len,q['S']))==LENGTHS;assert all(0<=c<83 for a in q['S'] for c in a);assert all(x!=y for a in q['S'] for x,y in zip(a,a[1:]));assert [V.lcp(q['S'][i],q['S'][j]) for i in range(9) for j in range(i+1,9)]==read('protocol.json')['framing']['prefix']
   if q['id'] in ['Q4','HG4']:assert all(a[t] not in a[max(0,t-4):t] for a in q['S'] for t in range(len(a)))
  groups={}
  for q in qs:groups.setdefault(q['trial'],[]).append(q)
  for t,group in groups.items():assert len({q['source_hash'] for q in group})==1;allpairs.append(dict(stage=stage,trial=t,cells=len(group),source_identical=True))
  for a in sorted({q['id'] for q in qs}):
   for control in [False,True]:
    chosen=[q for q in qs if q['id']==a and q['control']==control][:16 if stage=='confirm' else 4]
    for q in chosen:
     assert [V.physical(q['key'],body)[0] for body in q['S']]==q['pt'];s=ss[q['id'],q['trial'],control];v=V.measure(q,OPEN);err=max(abs(v[k]-s[k]) for k in v if v[k] is not None);assert err<1e-9;maxerr=max(maxerr,err)
     lag,opp=V.independent_lags(q['S']);assert lag==s['lag_counts'] and opp==s['opportunities'];err=abs(V.expected_deviance(s['bins'],[sum(opp[l:h]) for l,h in [(0,4),(4,8),(8,16),(16,32),(32,64)]])-s['shape']);assert err<1e-9;maxerr=max(maxerr,err)
     checks.append(dict(stage=stage,id=a,control=control,trial=q['trial'],physical_decode=True,independent_scalars=True,all64lags=True,shape_error=err))
   if stage=='pilot':replay.extend([q for q in qs if q['id']==a][:4])
 jobs=GEN/'replay_jobs.json';dst=GEN/'replay_packets.jsonl';jobs.write_text(json.dumps([{k:q[k] for k in ['id','trial','control','stage']} for q in replay]));node(['draw',jobs,dst,time.time()+300],'replay.log',300)
 assert rows(dst)==replay
 save('VALIDATION.json',dict(status='PASS',packets=total,roundtrip_characters=1027*total,independent_checks=checks,maximum_error=maxerr,all_length_range_opening_doubles=True,four_tick_repeat_gap=['Q4','HG4'],source_pair_checks=len(allpairs),seed_replays=len(replay),complete_replay_exact=True))
 clock('Stage6 independent validation checkpoint PASS')

if __name__=='__main__':globals()[sys.argv[1]]()
