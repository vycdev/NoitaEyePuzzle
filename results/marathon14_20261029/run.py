from common import *
import shape,onset,independent as V,random
EDGES=[(0,4),(4,8),(8,16),(16,32),(32,64)]
def verify():
 p=read('protocol.json');assert pin(OUT/'protocol.json')['sha256']==(OUT/'protocol.sha256').read_text().strip()
 for x in p['pins']:assert pin(x['path'])==x,x['path']
 return p
def simple(counts,opps):
 rates=[c/n for c,n in zip(counts,opps)];total=sum(counts[:4]);overall=total/sum(opps[:4]);early=rates[0];late=rates[3]
 x=[0,1,2,3];w=opps[:4];y=[math.log((c+.5)/n) for c,n in zip(counts[:4],w)];xm=sum(a*b for a,b in zip(w,x))/sum(w);ym=sum(a*b for a,b in zip(w,y))/sum(w)
 slope=sum(a*(b-xm)*(c-ym) for a,b,c in zip(w,x,y))/sum(a*(b-xm)**2 for a,b in zip(w,x));sh=shape.calculate(counts,opps)
 return dict(F_early=early/overall if overall else None,F_late=late/overall if overall else None,log_rate_slope=slope,R_early_over_R_flat=sh['R_early']/sh['R_flat'] if sh['R_early'] is not None and sh['R_flat'] else None)
SIMPLE_EYE=simple(shape.EYE_COUNTS,shape.EYE_OPPORTUNITIES)
def target_region():
 # Exact probability enumeration, no random draw: conditional iid66-return
 # geometry only. It is not a calibrated model for dependent Eye pairs.
 n=66;p=[c/n for c in shape.EYE_COUNTS[:4]];values={k:[] for k in SIMPLE_EYE};mass={k:0. for k in values};states=0
 lg=[math.lgamma(c+1) for c in range(n+1)];lnp=[math.log(x) for x in p]
 for a in range(n+1):
  for b in range(n-a+1):
   for c in range(n-a-b+1):
    co=[a,b,c,n-a-b-c];w=math.exp(lg[n]-sum(lg[x] for x in co)+sum(x*y for x,y in zip(co,lnp)));st=simple(co+[0],shape.EYE_OPPORTUNITIES);states+=1
    for k,v in st.items():
     if v is not None and math.isfinite(v):values[k].append((v,w));mass[k]+=w
 ranges={}
 for k,a in values.items():
  a.sort();s=0.;q=[];target=.025
  for v,w in a:
   s+=w
   if len(q)<2 and s>=target*mass[k]:q.append(v);target=.975
  assert len(q)==2;ranges[k]=dict(central95=q,finite_mass=mass[k],eye=SIMPLE_EYE[k])
 return dict(definition='Exact multinomial conditional66-return reference with probabilities4/66,11/66,17/66,34/66; marginal quantiles normalized over finite mass. Geometry, not independence-calibrated inference.',states=states,ranges=ranges)
def v5(s):return all(s[k] is not None and z['central95'][0]<=s[k]<=z['central95'][1] for k,z in read('V5_REGION.json')['ranges'].items())
def run_reading(S):
 lengths=[]
 for i,a in enumerate(S):
  for b in S[:i]:
   d=V.lcp(a,b)
   if not 0<d<min(len(a),len(b)):continue
   best=cur=0
   for t in range(d+1,min(len(a),len(b))):
    cur=cur+1 if a[t]==b[t] else 0;best=max(best,cur)
   lengths.append(best)
 return dict(longest_postfork_run=max(lengths,default=0),pairs_run_ge8=sum(x>=8 for x in lengths))
def corner(s):return s['b']>=110.904 and s['S2']<=66
def triple(s):return corner(s) and s['C6']>=32.5091324
def oc(s):return triple(s) and s['E8'] is not None and s['E8']<=.227
def cell(a):
 C=card();ca=C.summarize(a);bins=[sum(s['bins'][k] for s in a) for k in range(5)];opp=[sum(sum(s['opportunities'][lo:hi]) for s in a) for lo,hi in EDGES]
 z=dict(n=len(a),corner=sum(corner(s) for s in a),triple=sum(triple(s) for s in a),onset_corner=sum(oc(s) for s in a),onset_v5=sum(oc(s) and s['v5'] for s in a),v5_hits=sum(s['v5'] for s in a),D66_region_hits=sum(s['S2']>0 and s['shape']<=shape.REGION for s in a),card=ca,S2=dist([s['S2'] for s in a],66),C6=dist([s['C6'] for s in a],32.5091324),E8=dist([s['E8'] for s in a],15/66),D66=dist([s['shape'] for s in a],shape.EYE['shape']),bins=bins,bin_opportunities=opp,bin_rates=[c/n for c,n in zip(bins,opp)],guards=sum(s['guards'] for s in a),resets=sum(s['resets'] for s in a),expiries=sum(s['expiries'] for s in a),simple={k:dist([s[k] for s in a],v) for k,v in SIMPLE_EYE.items()},pooled_simple=simple(bins,opp),descriptive_run={k:dist([s[k] for s in a]) for k in ['longest_postfork_run','pairs_run_ge8']},packets_with_run_ge8=sum(s['pairs_run_ge8']>0 for s in a))
 z['structure_pass']=all(x['pass'] is True for x in ca['structure'].values()) and ca['doubles']==0;z['JOINT']=ca['pass'] and z['S2']['inside'];z['v5_cohort']=all(x['inside'] for x in z['simple'].values());return z
def strata(a):
 z=cell(a);z['per_language']={l:cell([s for s in a if s['language']==l]) for l in ['en','fi']};return z
def generate(stage,base,arms,n,reference=False):
 clock(stage+' before generation');verify();jobs=[dict(id=a,trial=t,control=c,stage=stage) for t in balanced(base,n) for a in arms for c in [False,True]]
 if reference:jobs += [dict(id='TB3',trial=t,control=False,stage=stage) for t in balanced(base,n)]
 src=GEN/(stage+'_jobs.json');dst=GEN/(stage+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n');remaining=min(3600,CAP-clock(stage+' before worker')-600);node(['draw',src,dst,time.time()+remaining],stage+'.log',remaining);clock(stage+' generation checkpoint');return rows(dst)
def score(stage,qs):
 clock(stage+' before score');C=card();ss=[]
 with (GEN/(stage+'_scores.jsonl')).open('x') as f:
  for i,q in enumerate(qs):
   s=C.score(q)[0];o=onset.recount(q['S']);assert o['S2']==q['values']['S2'];sh=shape.from_lags(o['lag_counts'],o['opportunities']);s.update({k:q[k] for k in ['id','trial','control','book','language']});s.update({k:o[k] for k in ['S2','E8','P8','median_onset','pairs_with_returns','lag_counts','opportunities','bins']});s.update({k:sh[k] for k in ['shape','R_early','R_flat']});s.update(C6=q['values']['C6'],guards=sum(x['guards'] for x in q['trace']),resets=sum(x['resets'] for x in q['trace']),expiries=sum(x['expiries'] for x in q['trace']));s.update(simple(o['bins'],[sum(o['opportunities'][lo:hi]) for lo,hi in EDGES]));s.update(run_reading(q['S']));s['v5']=v5(s);ss.append(s);f.write(json.dumps(s)+'\n')
   if(i+1)%64==0:clock(stage+' score checkpoint '+str(i+1))
 clock(stage+' score complete checkpoint');return ss
def summarize(ss,arms):return {a:strata([s for s in ss if s['id']==a and not s['control']]) for a in arms},{a:strata([s for s in ss if s['id']==a and s['control']]) for a in arms}
def paired_test(ss,arm):
 by={(s['id'],s['trial']):s for s in ss if not s['control']};trials=sorted(t for a,t in by if a==arm);d=[by[arm,t]['log_rate_slope']-by['TB3',t]['log_rate_slope'] for t in trials];observed=sum(d);seed=171900001+ENCODERS.index(arm);r=random.Random(seed);B=131071;ge=0
 for _ in range(B):
  mask=r.getrandbits(len(d));v=sum(x if mask>>i&1 else -x for i,x in enumerate(d));ge+=v>=observed-1e-12
 return dict(statistic='mean paired slope(idea) minus slope(fresh same-source/basekey TB3)',n=len(d),mean_difference=observed/len(d),permutations=B,seed=seed,ge=ge,p=(1+ge)/(B+1),ties='inclusive add-one',differences=d)
def pilot():
 verify();assert read('PRECHECK.json')['status']=='PASS';clock('Stage2 before binding pilot32');ss=score('pilot',generate('pilot',171020000,ENCODERS,32,True));cells,nulls=summarize(ss,ENCODERS);tests={a:paired_test(ss,a) for a in ENCODERS};eligible=[]
 for a,z in cells.items():
  z['slope_gate']=z['pooled_simple']['log_rate_slope']>=0 or tests[a]['p']<.01;z['advance']=z['slope_gate'] and z['S2']['inside'] and z['structure_pass']
  if z['advance']:eligible.append(a)
 selected=sorted(eligible,key=lambda a:(-cells[a]['onset_v5'],-cells[a]['pooled_simple']['log_rate_slope'],ENCODERS.index(a)))[:2]
 save('PILOT.json',dict(status='COMPLETE',cells=cells,key_shuffled_controls=nulls,TB3_paired_reference=strata([s for s in ss if s['id']=='TB3']),paired_tests=tests,eligible=eligible,screen_selected=selected));clock('Stage2 pilot checkpoint '+str(selected))
def screen():
 clock('Stage3 before screen128');arms=read('PILOT.json')['screen_selected']
 if not arms:save('SCREEN.json',dict(status='NOT_RUN binding pilot stop',cells={},selected=[]));clock('Stage3 screen not run checkpoint');return
 ss=score('screen',generate('screen',171100000,arms,128));cells,nulls=summarize(ss,arms);selected=sorted(arms,key=lambda a:(-cells[a]['onset_v5'],-cells[a]['pooled_simple']['log_rate_slope'],ENCODERS.index(a)))[:1];save('SCREEN.json',dict(status='COMPLETE',cells=cells,key_shuffled_controls=nulls,selected=selected));clock('Stage3 screen checkpoint '+str(selected))
def confirm():
 clock('Stage3 before confirmation256');arms=read('SCREEN.json')['selected'];cells={};nulls={}
 if arms:
  ss=score('confirm',generate('confirm',171200000,arms,256));cells,nulls=summarize(ss,arms)
  for a,z in cells.items():z['reading']='TAIL+SHAPE LEAD' if z['onset_v5']>=5 and z['v5_cohort'] and z['pooled_simple']['log_rate_slope']>=0 and z['JOINT'] and z['structure_pass'] else 'WEAK' if z['S2']['inside'] and z['simple']['log_rate_slope']['inside'] else 'NONE'
 reading=next(iter(cells.values()))['reading'] if cells else 'NONE';save('CONFIRM.json',dict(status='COMPLETE' if arms else 'NOT_RUN binding pilot stop',cells=cells,key_shuffled_controls=nulls,reading=reading));clock('Stage3 confirmation checkpoint '+reading)
def independent_runs(S):
 longest=0;pairs=0
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j];first=next((k for k,(x,y) in enumerate(zip(a,b)) if x!=y),None)
   if first is None or first==0:continue
   equal=[k for k in range(first+1,min(len(a),len(b))) if a[k]==b[k]];best=0;start=0
   for n,k in enumerate(equal):
    if n==0 or k!=equal[n-1]+1:start=k
    best=max(best,k-start+1)
   longest=max(longest,best);pairs+=best>=8
 return dict(longest_postfork_run=longest,pairs_run_ge8=pairs)
def validate():
 verify();clock('Stage4 before independent16 and replay8');total=0;allpairs=0;available=[]
 for stage in ['pilot','screen','confirm']:
  path=GEN/(stage+'_packets.jsonl')
  if not path.exists():continue
  qs=rows(path);total+=len(qs);ss={(s['id'],s['trial'],s['control']):s for s in rows(GEN/(stage+'_scores.jsonl'))};groups={}
  for q in qs:
   assert list(map(len,q['S']))==LENGTHS;assert all(0<=c<83 for a in q['S'] for c in a);assert all(x!=y for a in q['S'] for x,y in zip(a,a[1:]));assert [V.lcp(q['S'][i],q['S'][j]) for i in range(9) for j in range(i+1,9)]==read('protocol.json')['framing']['prefix'];groups.setdefault(q['trial'],[]).append(q)
  for group in groups.values():assert len({q['source_hash'] for q in group})==1;allpairs+=1
  for a in sorted({q['id'] for q in qs}):
   for c in [False,True]:
    for l in ['en','fi']:
     can=[q for q in qs if q['id']==a and q['control']==c and q['language']==l]
     if can:available.append((stage,can[0],ss[a,can[0]['trial'],c]))
 # Choose16 spanning every original/control law, language and stages when available.
 chosen=[];seen=set()
 for item in reversed(available):
  _,q,_=item;tag=(q['id'],q['control'])
  if tag not in seen:chosen.append(item);seen.add(tag)
 for item in available:
  if len(chosen)>=16:break
  if item not in chosen:chosen.append(item)
 checks=[];maxerr=0.
 for stage,q,s in chosen:
  assert [V.physical(q['key'],body)[0] for body in q['S']]==q['pt'];v=V.measure(q,OPEN);err=max(abs(v[k]-s[k]) for k in v if v[k] is not None);assert err<1e-9;maxerr=max(maxerr,err);lag,opp=V.independent_lags(q['S']);assert lag==s['lag_counts'] and opp==s['opportunities'];assert independent_runs(q['S'])=={k:s[k] for k in independent_runs(q['S'])};err=abs(V.expected_deviance(s['bins'],[sum(opp[l:h]) for l,h in EDGES])-s['shape']);assert err<1e-9;maxerr=max(maxerr,err);checks.append(dict(stage=stage,id=q['id'],control=q['control'],language=q['language'],trial=q['trial'],physical_decode=True,independent_scalars=True,all64lags=True,independent_runs=True,D66_error=err))
 assert len(checks)==16;replayed=chosen[:8];src=GEN/'replay_jobs.json';dst=GEN/'replay_packets.jsonl';src.write_text(json.dumps([{k:q[k] for k in ['id','trial','control','stage']} for _,q,_ in replayed])+'\n');node(['draw',src,dst,time.time()+300],'replay.log',300);assert rows(dst)==[q for _,q,_ in replayed]
 save('VALIDATION.json',dict(status='PASS',packets=total,roundtrip_characters=1027*total,independent_checks=checks,maximum_error=maxerr,all_length_range_opening_doubles=True,source_pair_checks=allpairs,seed_replays=8,complete_replay_exact=True));clock('Stage4 validation PASS checkpoint')
if __name__=='__main__':globals()[sys.argv[1]]()
