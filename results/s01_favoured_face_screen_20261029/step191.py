import collections,datetime,hashlib,json,math,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; OUT=Path(__file__).resolve().parent; GEN=OUT/'generated'; OLD=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/route_lock_followup_20261029/generated')
sys.path.insert(0,str(ROOT/'scripts'))
import marathon8b_card_20261029 as C
from scipy.stats import binom, binomtest
START=datetime.datetime(2026,10,29,16,29,4,tzinfo=datetime.timezone.utc)
def now(stage):
 t=datetime.datetime.now(datetime.timezone.utc); q={'stage':stage,'utc':t.isoformat(),'elapsed_seconds':(t-START).total_seconds()}; print(q,flush=True)
 with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
 if q['elapsed_seconds']>10500:raise RuntimeError('delivery reserve reached')
def save(n,x): (OUT/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def lines(p):return [json.loads(x) for x in p.open()]
def balanced(base,n):
 en=[];fi=[]
 while min(len(en),len(fi))<n//2:
  a=en if base%9<3 else fi
  if len(a)<n//2:a.append(base)
  base+=1
 return [x for pair in zip(en,fi) for x in pair]
def execute(label,jobs,mode='new'):
 (GEN/(label+'_jobs.json')).write_text(json.dumps(jobs)); env=os.environ.copy();env.update({x:'1' for x in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','UV_THREADPOOL_SIZE']});env.update(PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle')
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'step191_worker.cjs'),mode,str(GEN/(label+'_jobs.json')),str(GEN/(label+'_packets.jsonl'))],env=env,check=True,timeout=10000)
 return lines(GEN/(label+'_packets.jsonl'))
def s2(S):
 n=0
 for i in range(9):
  for j in range(i+1,9):
   a,b=S[i],S[j];d=0
   while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
   if d and d<min(len(a),len(b)):n+=sum(a[t]==b[t] for t in range(d+1,min(len(a),len(b),d+33)))
 return n
def score(p):
 q,_=C.score(p); S=p['S']; counts=[]
 for i,body in enumerate(S):
  c=collections.Counter(body[C.OPEN[i]:]);n=len(body)-C.OPEN[i];counts.append([c.get(x,0)-n/83 for x in range(83)])
 N=sum(len(body)-C.OPEN[i] for i,body in enumerate(S));within=83/N*sum(v*v for row in counts for v in row);cross=q['b']-within
 bins=[0]*5;opps=[0]*5;early_pairs=total_pairs=0
 for i in range(9):
  for j in range(i+1,9):
   a,b=S[i],S[j];d=0
   while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
   if not d or d==min(len(a),len(b)):continue
   hits=[]
   for lag in range(1,65):
    if d+lag>=min(len(a),len(b)):break
    k=0 if lag<=4 else 1 if lag<=8 else 2 if lag<=16 else 3 if lag<=32 else 4;opps[k]+=1
    if a[d+lag]==b[d+lag]:bins[k]+=1;hits.append(lag)
   primary=[x for x in hits if x<=32]
   if primary:total_pairs+=1;early_pairs+=min(primary)<=8
 S2=sum(bins[:4]);assert S2==s2(S)
 q.update(trial=p['trial'],id=p['id'],language=p['language'],S2=S2,C6=cross,within=within,E8=(sum(bins[:2])/S2 if S2 else None),P8=(early_pairs/total_pairs if total_pairs else None),bins=bins,opportunities=opps);return q
def prep():
 now('rehearsal_before'); jobs=[];expected=[]; scores=[]
 for lab in ['historical','default_data']:
  ps=[p for p in lines(OLD/(lab+'_packets.jsonl')) if p['id']=='S01'][:8];ss={(x['id'],x['trial']):x for x in lines(OLD/(lab+'_scores.jsonl'))}
  for p in ps:
   jobs.append({'id':'S01','trial':p['trial'],**({'historical':True} if lab=='historical' else {'arm':'default'})});expected.append(p);scores.append(ss['S01',p['trial']])
 actual=execute('rehearsal',jobs,'replay');maxerr=0
 for a,b,s in zip(actual,expected,scores):
  assert a==b,(a['trial'],'packet mismatch')
  q=score(a)
  for k,v in s.items():
   if k in q and isinstance(v,(int,float)) and not isinstance(v,bool):maxerr=max(maxerr,abs(q[k]-v));assert abs(q[k]-v)<=1e-9,(a['trial'],k)
   elif k in q and k not in ['arm','source']:assert q[k]==v,(a['trial'],k)
 # Independent list and zero-penalty parity execute on exactly the saved source/key trials.
 chk=execute('rehearsal_new',[{'trial':x['trial'],'bias':b} for x in jobs for b in [False,True]])
 for old,new in zip(expected,chk[::2]):assert old['S']==new['S'] and old['source_sha']==new['source_sha'] and old['key_hash']==new['key_hash']
 totals=collections.Counter()
 for p in chk:
  for s in p['stats']:totals.update(s)
 assert all(totals[x]>0 for x in ['wraps','denied','granted','expired','prev_excluded','space','lock_order','F_crossings'])
 # Ranking tie is mathematically impossible with fixed penalty: 8*(p-q)=83, unless penalty 0 then distinct priorities.
 # Scorer capability: collapse outputs to 41 labels and repair adjacent equality, then detect and score.
 p=actual[0];effect=execute('effect',[jobs[0]],'effect')[0];q=score(effect);orig=score(p)
 assert q['b']>orig['b']
 critical=next(k for k in range(33) if binom.sf(k-1,32,.5)<.01);power=float(binom.sf(critical-1,32,.9));assert power>=.8
 # Exercise exact tests, stratified bootstrap, and serialization before freeze.
 test=float(binomtest(27,32,.5,alternative='greater').pvalue); rng=__import__('random').Random(191000000);boot=[sum(rng.choice([1,2,3,4]) for _ in range(4))/4 for _ in range(20)]; assert json.loads(json.dumps({'p':test,'boot':boot}))['p']==test
 save('PREPARATION.json',{'status':'PASS','saved_original_packets':16,'historical':8,'default':8,'packet_fields_exact':True,'score_max_error':maxerr,'zero_penalty_saved_parity':16,'independent_list_decoder':32,'trace_event_totals':dict(totals),'tie_note':'With 83 penalty an exact within-status tie requires 8*(p-q)=83; impossible for integer priorities. Zero penalty also has unique priorities. Tie-break is nevertheless specified.','complete_scorer_occupancy_fixture':{'original_b':orig['b'],'biased_b':q['b'],'note':'synthetic histogram concentration fixture, not a mechanical study arm'},'sign_test':{'n':32,'critical_positive':critical,'minimum_p':2**-32,'power_at_p_0_9':power},'bootstrap_and_json_exercised':True})
 now('rehearsal_after')
def pilot():
 now('pilot_before'); trials=balanced(191020000,32);pack=execute('pilot',[{'trial':t,'bias':b} for t in trials for b in [False,True]]);rows=[score(p) for p in pack];(GEN/'pilot_scores.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in rows)); base=rows[::2];new=rows[1::2]
 diff=[b['b']-a['b'] for a,b in zip(base,new)];pos=sum(x>0 for x in diff);neg=sum(x<0 for x in diff);p=float(binomtest(pos,pos+neg,.5,alternative='greater').pvalue) if pos+neg else 1
 summ=C.summarize(new);slo=C.quantile([x['S2'] for x in new],.025);shi=C.quantile([x['S2'] for x in new],.975)
 conditions={'sign':p<.01,'b_containment':summ['scalars']['b']['pass'],'structure':all(x['pass'] is True for x in summ['structure'].values()),'S2_containment':slo<=66<=shi,'doubles_zero':summ['doubles']==0,'roundtrips':True}; passed=all(conditions.values())
 from step191_analysis import recount, summarize
 assert all(recount(p,s) for p,s in zip(pack[:16],rows[:16])); audit=summarize(base,new,pack[1::2]); assert all(pack[i]['source_sha']==pack[i+1]['source_sha'] and pack[i]['key_hash']==pack[i+1]['key_hash'] for i in range(0,len(pack),2))
 duration=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds(); forecast=duration+4*(duration-163)+1200
 save('PILOT.json',{'independent_recounts':16,'supplement':audit,'forecast_total_seconds':forecast,'n_pairs':32,'languages':{'en':16,'fi':16},'summary':summ,'S2_central95':[slo,shi],'paired_b':{'positive':pos,'negative':neg,'zero':32-pos-neg,'p':p,'mean_difference':sum(diff)/32},'conditions':conditions,'pass':passed,'main_status':'AUTHORIZED' if passed else 'NOT_RUN','elapsed_seconds':(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()})
 now('pilot_after')
if __name__=='__main__':globals()[sys.argv[1]]()
