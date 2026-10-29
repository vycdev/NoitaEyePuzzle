from common import *
import shape,onset,independent as V,random
EDGES=[(0,4),(4,8),(8,16),(16,32),(32,64)]
def verify():
 p=read('protocol.json');assert pin(OUT/'protocol.json')['sha256']==(OUT/'protocol.sha256').read_text().strip()
 for x in p['pins']:assert pin(x['path'])==x,x['path']
 return p
def simple(counts,opps):
 rates=[c/n for c,n in zip(counts,opps)];total=sum(counts[:4]);overall=total/sum(opps[:4]);early=rates[0];late=rates[3]
 # Opportunity-weighted OLS log-rate versus bin index, Jeffreys half-count.
 x=[0,1,2,3];w=opps[:4];y=[math.log((c+.5)/n) for c,n in zip(counts[:4],w)];xm=sum(a*b for a,b in zip(w,x))/sum(w);ym=sum(a*b for a,b in zip(w,y))/sum(w)
 slope=sum(a*(b-xm)*(c-ym) for a,b,c in zip(w,x,y))/sum(a*(b-xm)**2 for a,b in zip(w,x));sh=shape.calculate(counts,opps)
 return dict(F_early=early/overall if overall else None,F_late=late/overall if overall else None,log_rate_slope=slope,R_early_over_R_flat=sh['R_early']/sh['R_flat'] if sh['R_early'] is not None and sh['R_flat'] else None)
SIMPLE_EYE=simple(shape.EYE_COUNTS,shape.EYE_OPPORTUNITIES)
def ranked(xs,eye):
 z=dist(xs,eye);n=z['n'];z['lower_add_one_rank']=(1+z['le'])/(n+1) if n else None;return z
def region(s):return s['S2']>0 and s['shape']<=shape.REGION
def corner(s):return s['b']>=110.904 and s['S2']<=66
def triple(s):return corner(s) and s['C6']>=32.5091324
def oc(s):return triple(s) and s['E8'] is not None and s['E8']<=.227
def cell(a):
 C=card();ca=C.summarize(a);bins=[sum(s['bins'][k] for s in a) for k in range(5)];opp=[sum(sum(s['opportunities'][lo:hi]) for s in a) for lo,hi in EDGES]
 z=dict(n=len(a),corner=sum(corner(s) for s in a),triple=sum(triple(s) for s in a),onset_corner=sum(oc(s) for s in a),onset_shape=sum(oc(s) and region(s) for s in a),shape_hits=sum(region(s) for s in a),card=ca,S2=dist([s['S2'] for s in a],66),C6=dist([s['C6'] for s in a],32.5091324),b=dist([s['b'] for s in a],110.9041095890411),E8=dist([s['E8'] for s in a],15/66),shape=ranked([s['shape'] for s in a],shape.EYE['shape']),bins=bins,bin_opportunities=opp,bin_rates=[c/n for c,n in zip(bins,opp)],guards=sum(s['guards'] for s in a),simple={k:ranked([s[k] for s in a],v) for k,v in SIMPLE_EYE.items()},pooled_simple=simple(bins,opp))
 z['R_early']=ranked([s['R_early'] for s in a],shape.EYE['R_early']);z['R_flat']=ranked([s['R_flat'] for s in a],shape.EYE['R_flat'])
 z['structure_pass']=all(x['pass'] is True for x in ca['structure'].values()) and ca['doubles']==0;z['JOINT']=ca['pass'] and z['S2']['inside'];return z
def strata(a):
 z=cell(a);z['per_language']={l:cell([s for s in a if s['language']==l]) for l in ['en','fi']};return z
def authenticate(folder,name):
 mf=json.loads((folder/'GENERATED_MANIFEST.json').read_text());p=folder/'generated'/name;x=pin(p);assert x==next(z for z in mf['files'] if Path(z['path']).name==name);return x
def check_saved():
 clock('Stage0 before saved-packet gate; no fresh draw');C=card();old=ROOT/'results/marathon13_20261029';tb=ROOT/'results/tc_late_onset_20261029';s140=ROOT/'results/tc_lag_profile_20261029';auth=[]
 for folder in [old,tb]:
  for name in ['pilot_packets.jsonl','pilot_scores.jsonl'] if folder==old else ['confirm_packets.jsonl','confirm_scores.jsonl']:auth.append(authenticate(folder,name))
 auth.append(authenticate(s140,'saved_shape_scores.jsonl'))
 originals=rows(old/'generated/pilot_packets.jsonl');saved=[(q,'148') for a in ['Q4','TS4'] for q in [z for z in originals if z['id']==a and not z['control']][:8]]
 saved += [(q,'121') for q in [z for z in rows(tb/'generated/confirm_packets.jsonl') if z['id']=='TB3'][:8]]
 refs={(s['id'],s['trial'],s.get('control',False)):s for s in rows(old/'generated/pilot_scores.jsonl')+rows(tb/'generated/confirm_scores.jsonl')};shapes={(s['id'],s['trial']):s for s in rows(s140/'generated/saved_shape_scores.jsonl')}
 jobs=[dict(saved_kind=kind,job={k:q[k] for k in (['id','trial','control','stage'] if kind=='148' else ['id','trial','m','level','c','stage'])}) for q,kind in saved]
 src=GEN/'saved_v2_jobs.json';dst=GEN/'saved_v2_replays.jsonl';src.write_text(json.dumps(jobs)+'\n');node(['saved',src,dst,time.time()+300],'saved_v2.log',300);checks=[];maxerr=0.
 for (q,kind),r in zip(saved,rows(dst)):
  assert r==q,('exact packet replay',q['id'],q['trial']);s=refs[q['id'],q['trial'],q.get('control',False)];ca=C.score(r)[0]
  for k,v in ca.items():
   if isinstance(v,float):maxerr=max(maxerr,abs(v-s[k]));assert abs(v-s[k])<1e-9,(k,v,s[k])
   else:assert v==s[k],k
  o=onset.recount(r['S']);lag,opp=V.independent_lags(r['S']);assert lag==o['lag_counts']==s['lag_counts'] and opp==o['opportunities']==s['opportunities'];assert o['S2']==s['S2']==r['values']['S2'];sh=shape.from_lags(lag,opp);expected=s if kind=='148' else shapes[q['id'],q['trial']];assert sh['shape']==expected['shape']
  assert [V.physical(r['key'] if kind=='148' else {**r['key'],'id':'BASE'},a)[0] for a in r['S']]==r['pt'];checks.append(dict(id=q['id'],trial=q['trial'],ciphertext_exact=True,full_packet_exact=True,roundtrip=True,S2=s['S2'],D66=sh['shape'],card_v2_all_fields_exact=True))
 assert len(checks)==24;assert shape.fixtures()==json.loads((old/'D66_HAND_FIXTURE.json').read_text())
 save('PRECHECK.json',dict(status='PASS',n=24,by_arm={'Q4':8,'TS4':8,'TB3':8},checks=checks,maximum_card_error=maxerr,authenticated=auth,D66_hand=True));clock('Stage0 saved gate PASS checkpoint; no fresh draw')
def generate(stage,base,arms,n,reference=False):
 clock(stage+' before generation');verify();jobs=[dict(id=a,trial=t,control=c,stage=stage) for t in balanced(base,n) for a in arms for c in [False,True]]
 if reference:jobs += [dict(id='TB3',trial=t,control=False,stage=stage) for t in balanced(base,n)]
 src=GEN/(stage+'_jobs.json');dst=GEN/(stage+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n');remaining=min(3600,CAP-clock(stage+' before worker')-600);node(['draw',src,dst,time.time()+remaining],stage+'.log',remaining);clock(stage+' generation checkpoint');return rows(dst)
def score(stage,qs):
 clock(stage+' before score');C=card();ss=[]
 with (GEN/(stage+'_scores.jsonl')).open('x') as f:
  for i,q in enumerate(qs):
   s=C.score(q)[0];o=onset.recount(q['S']);assert o['S2']==q['values']['S2'];sh=shape.from_lags(o['lag_counts'],o['opportunities']);s.update({k:q[k] for k in ['id','trial','control','book','language']});s.update({k:o[k] for k in ['S2','E8','P8','median_onset','pairs_with_returns','lag_counts','opportunities','bins']});s.update({k:sh[k] for k in ['shape','R_early','R_flat']});s.update(C6=q['values']['C6'],guards=sum(x['guards'] for x in q['trace']));s.update(simple(o['bins'],[sum(o['opportunities'][lo:hi]) for lo,hi in EDGES]));ss.append(s);f.write(json.dumps(s)+'\n')
   if(i+1)%64==0:clock(stage+' score checkpoint '+str(i+1))
 clock(stage+' score complete checkpoint');return ss
def summarize(ss,arms):return {a:strata([s for s in ss if s['id']==a and not s['control']]) for a in arms},{a:strata([s for s in ss if s['id']==a and s['control']]) for a in arms}
def paired_test(ss):
 by={(s['id'],s['trial']):s for s in ss if not s['control']};trials=sorted(t for a,t in by if a=='QTC');d=[by['QTC',t]['shape']-by['TB3',t]['shape'] for t in trials];observed=sum(d);r=random.Random(156900001);B=131071;le=0
 for _ in range(B):
  mask=r.getrandbits(len(d));v=sum(x if mask>>i&1 else -x for i,x in enumerate(d));le+=v<=observed+1e-12
 return dict(statistic='mean paired QTC D66 minus fresh same-source/same-base-key TB3',n=len(d),mean_difference=observed/len(d),permutations=B,seed=156900001,le=le,p=(1+le)/(B+1),ties='inclusive',differences=d)
def pilot():
 verify();assert read('PRECHECK.json')['status']=='PASS';clock('Stage1 before binding pilot32');ss=score('pilot',generate('pilot',156020000,ENCODERS,32,True));cells,nulls=summarize(ss,ENCODERS);eligible=[a for a in ENCODERS if a.startswith('QM') and cells[a]['structure_pass'] and cells[a]['S2']['inside']];selected=sorted(eligible,key=lambda a:(-cells[a]['onset_shape'],cells[a]['shape']['median'],int(a[2:])))[:1];test=paired_test(ss);qtc=test['p']<.01 and cells['QTC']['structure_pass'];arms=selected+(['QTC'] if qtc else [])
 save('PILOT.json',dict(status='COMPLETE',cells=cells,key_shuffled_controls=nulls,TB3_paired_reference=strata([s for s in ss if s['id']=='TB3']),QTC_paired_test=test,QM_eligible=eligible,QM_selected=selected,screen_selected=arms,QTC_advance=qtc,S2_curve={a:cells[a]['S2'] for a in ENCODERS if a.startswith('QM')}));clock('Stage1 pilot checkpoint '+str(arms))
def screen():
 clock('Stage2 before screen128');arms=read('PILOT.json')['screen_selected']
 if not arms:save('SCREEN.json',dict(status='NOT_RUN binding pilot stop',cells={},selected=[]));clock('Stage2 screen not run checkpoint');return
 ss=score('screen',generate('screen',156100000,arms,128));cells,nulls=summarize(ss,arms);selected=sorted(arms,key=lambda a:(-cells[a]['onset_shape'],cells[a]['shape']['median'],ENCODERS.index(a)))[:1];save('SCREEN.json',dict(status='COMPLETE',cells=cells,key_shuffled_controls=nulls,selected=selected));clock('Stage2 screen checkpoint '+str(selected))
def confirm():
 clock('Stage2 before confirmation256');arms=read('SCREEN.json')['selected'];cells={};nulls={}
 if arms:
  ss=score('confirm',generate('confirm',156200000,arms,256));cells,nulls=summarize(ss,arms)
  for a,z in cells.items():z['reading']='SHAPE LEAD' if z['onset_shape']>=5 and z['JOINT'] and z['structure_pass'] else 'WEAK' if z['shape_hits']>0 and z['S2']['inside'] else 'NONE'
 reading=next(iter(cells.values()))['reading'] if cells else 'NONE (binding pilot stop; confirmation unavailable)';save('CONFIRM.json',dict(status='COMPLETE' if arms else 'NOT_RUN binding pilot stop',cells=cells,key_shuffled_controls=nulls,reading=reading));clock('Stage2 confirmation checkpoint '+reading)
def validate():
 verify();clock('Validation before independent16');checks=[];total=0;maxerr=0.;available=[];allpairs=0
 for stage in ['pilot','screen','confirm']:
  path=GEN/(stage+'_packets.jsonl')
  if not path.exists():continue
  qs=rows(path);total+=len(qs);ss={(s['id'],s['trial'],s['control']):s for s in rows(GEN/(stage+'_scores.jsonl'))};groups={}
  for q in qs:
   assert list(map(len,q['S']))==LENGTHS;assert all(0<=c<83 for a in q['S'] for c in a);assert all(x!=y for a in q['S'] for x,y in zip(a,a[1:]));assert [V.lcp(q['S'][i],q['S'][j]) for i in range(9) for j in range(i+1,9)]==read('protocol.json')['framing']['prefix'];groups.setdefault(q['trial'],[]).append(q)
   if q['id']!='TB3':assert all(a[t] not in a[max(0,t-4):t] for a in q['S'] for t in range(len(a)))
   V.action_law(q['key'])
  for group in groups.values():assert len({q['source_hash'] for q in group})==1;allpairs+=1
  for a in sorted({q['id'] for q in qs}):
   for c in [False,True]:
    for l in ['en','fi']:
     candidates=[q for q in qs if q['id']==a and q['control']==c and q['language']==l]
     if candidates:available.append((stage,candidates[0],ss[a,candidates[0]['trial'],c]))
 if len(available)>16:
  chosen=[];seen=set()
  for item in available:
   stage,q,s=item;tag=(q['id'],q['control'])
   if tag not in seen:chosen.append(item);seen.add(tag)
  for item in reversed(available):
   if len(chosen)>=16:break
   if item not in chosen:chosen.append(item)
 else:chosen=available
 for stage,q,s in chosen:
  assert [V.physical(q['key'],body)[0] for body in q['S']]==q['pt'];v=V.measure(q,OPEN);err=max(abs(v[k]-s[k]) for k in v if v[k] is not None);assert err<1e-9;maxerr=max(maxerr,err);lag,opp=V.independent_lags(q['S']);assert lag==s['lag_counts'] and opp==s['opportunities'];err=abs(V.expected_deviance(s['bins'],[sum(opp[l:h]) for l,h in EDGES])-s['shape']);assert err<1e-9;maxerr=max(maxerr,err);checks.append(dict(stage=stage,id=q['id'],control=q['control'],language=q['language'],trial=q['trial'],physical_decode=True,independent_scalars=True,all64lags=True,D66_error=err))
 assert len(checks)==16;src=GEN/'replay_jobs.json';dst=GEN/'replay_packets.jsonl';src.write_text(json.dumps([{k:q[k] for k in ['id','trial','control','stage']} for _,q,_ in chosen])+'\n');node(['draw',src,dst,time.time()+300],'replay.log',300);assert rows(dst)==[q for _,q,_ in chosen]
 save('VALIDATION.json',dict(status='PASS',packets=total,roundtrip_characters=1027*total,independent_checks=checks,maximum_error=maxerr,all_length_range_opening_doubles=True,all_action_constructions=True,four_tick_repeat_gap='all QM/QTC originals and controls',source_pair_checks=allpairs,seed_replays=16,complete_replay_exact=True));clock('Validation independent16 PASS checkpoint')
if __name__=='__main__':globals()[sys.argv[1]]()
