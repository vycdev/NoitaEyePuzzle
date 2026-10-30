import sys,math,time,json,pathlib,collections,hashlib
from engine665 import D,G,MAIN,clock,lines,dump,readpackets,OPEN
from replay665 import replay,verify
import consumer665

def select():
 rows=[x for x in lines(G/'contributions.jsonl') if x['arm']=='R_6_3']; selected=[]
 for lang in ('en','fi'):
  choices=sorted((x for x in rows if x['language']==lang),key=lambda x:x['trial']); seen=set(); chosen=[]
  for x in choices:
   if x['book'] not in seen:chosen.append(x);seen.add(x['book'])
  assert len(chosen)<=8
  for x in choices:
   if len(chosen)==8:break
   if x not in chosen:chosen.append(x)
  selected+=chosen
 assert len(selected)==16 and len({x['book'] for x in selected})==9
 ids=[x['trial'] for x in selected];regen=[x['trial'] for lang in ('en','fi') for x in selected if x['language']==lang][:0]
 regen=[x['trial'] for x in selected if x['language']=='en'][:4]+[x['trial'] for x in selected if x['language']=='fi'][:4]
 dump(D/'VALIDATION_SELECTION.json',{'method':'for each language select first trial per book, then earliest remaining until eight; seed subset first four in each language, all chosen before packet replay','physical':[{k:x[k] for k in ('trial','language','book')} for x in selected],'seed_trials':regen})
 return ids,regen

def validate():
 clock('validation_before');ids,seedids=select(); saved={(r['trial'],r['arm']):r for r in lines(G/'contributions.jsonl')}; jobs=json.load(open(MAIN/'jobs.json'));j={(x['trial'],x['id']):x for x in jobs if x['id'] in ('R_6_3','K0')};assert len(j)==8192
 for (t,a),v in j.items():assert v['stage']=='main' and v['null']==(a=='R_6_3')
 physical=[];maxerr=0.;recount=0;packets=[]
 for p in lines(MAIN/'packets.jsonl'):
  if p['id'] not in ('R_6_3','K0') or p['control']:continue
  r=saved[p['trial'],p['id']];h=[collections.Counter(s[o:]) for s,o in zip(p['S'],OPEN)];assert [[c.get(a,0) for a in range(83)] for c in h]==r['counts']
  n=sum(sum(c.values()) for c in h);counts=[sum(c.get(a,0) for c in h) for a in range(83)];b=(83*sum(c*c for c in counts)/n)-n;assert math.isclose(b,r['b'],abs_tol=1e-8);maxerr=max(maxerr,abs(b-r['producer_b']));assert math.isclose(b,r['producer_b'],abs_tol=1e-8);recount+=1
  if p['trial'] in ids:
   chars=verify(p);physical.append({'trial':p['trial'],'arm':p['id'],'chars':chars,'histogram_and_b':'PASS'});packets.append(p)
 assert recount==8192 and len(physical)==32 and len({p['trial'] for p in physical})==16
 clock('independent_recount_physical_checkpoint');seed=replay(seedids,[p for p in packets if p['trial'] in seedids],'validation_regen');clock('seed_replay_checkpoint')
 t=time.monotonic();consumer665.consume(G/'contributions.jsonl',G/'empty_rebuild',2000)
 for name in ('SUMMARY.json','TABLES.md'):assert (G/'summary'/name).read_bytes()==(G/'empty_rebuild'/name).read_bytes()
 summary=json.load(open(G/'summary/SUMMARY.json'));med=summary['distributions']['all/own_corner'];assert abs(med['R']['median']-84.563927)<1e-6 and abs(med['K']['median']-135.917810)<3e-6
 dump(D/'VALIDATION.json',{'independent_counter_histograms':recount,'independent_b_max_producer_absolute_error':maxerr,'physical':physical,'seed_replay':seed,'job_role_count':len(j),'published_median_comparison':{'R':med['R']['median'],'K':med['K']['median'],'published_R':84.563927,'published_K':135.917810,'difference_in_published_rounding':True},'empty_rebuild_byte_equal':['SUMMARY.json','TABLES.md'],'empty_rebuild_seconds':time.monotonic()-t,'scope':'histograms and supplied-key physical replay only; no whole-cohort graph/floor certification'})
 clock('validation_checkpoint')
if __name__=='__main__':validate()
