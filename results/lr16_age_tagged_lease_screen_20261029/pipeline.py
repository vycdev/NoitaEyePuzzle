import os,sys,json,time,datetime,hashlib,math,random,subprocess,importlib.util,collections
from pathlib import Path
for x in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[x]='1'
sys.dont_write_bytecode=True
from scipy.stats import binomtest,binom
P=Path(__file__).resolve().parent;G=P/'generated';R=G/'runtime';W=R/'results/marathon11_20261029/worker189.cjs';START=datetime.datetime.fromisoformat('2026-10-29T16:29:01+00:00');DEADLINE=START.timestamp()+10800
os.environ.update(NOITA_DATA_ROOT=str(R),TMPDIR=str(G),XDG_CACHE_HOME=str(G),PYTHONDONTWRITEBYTECODE='1')
def clk(stage):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();assert elapsed<10800
 z={'stage':stage,'utc':now.isoformat(),'elapsed_seconds':elapsed,'remaining_seconds':10800-elapsed};
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True)
def digest(p):
 b=Path(p).read_bytes();return {'path':str(p.relative_to(P)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(n,x):(P/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def mod(n,p):
 z=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(z);z.loader.exec_module(m);return m
card=mod('card',R/'scripts/marathon8b_card_20261029.py');on=mod('onset',R/'results/return_onset_20261029/onset.py');shape=mod('shape',R/'results/tc_lag_profile_20261029/shape.py');counter=mod('counter',R/'results/lag_shape_redteam_20261029/counter.py');ind=mod('ind',P/'independent.py')
def balanced(base,n):
 en=[];fi=[]
 while len(en)<n//2 or len(fi)<n//2:
  a=en if base%9<3 else fi
  if len(a)<n//2:a.append(base)
  base+=1
 return [x for a in zip(en,fi) for x in a]
def node(mode,jobs,name):
 clk('before '+name);src=G/(name+'_jobs.json');dst=G/(name+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n');
 with (G/(name+'.log')).open('w') as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(W),mode,str(src),str(dst),str(DEADLINE-1200)],stdout=log,stderr=log,check=True,timeout=max(1,DEADLINE-time.time()-1200))
 a=[json.loads(x) for x in dst.read_text().splitlines()];assert len(a)==len(jobs);clk(name+' generated');return a
def score(p):
 s=card.score(p)[0];o=on.recount(p['S']);s.update({k:o[k] for k in ['E8','P8','S2','median_onset']});s['C6']=p['values']['C6'];s.update(id=p['id'],trial=p['trial'],language=p.get('language'));assert s['S2']==p['values']['S2'] and abs(s['b']-p['values']['b'])<1e-8
 c,op=counter.pool(counter.count_packet(p['S']));s['bins']=c;s['opportunities']=op;s['D66']=shape.calculate(c,op)['shape'];s['marginals']=counter.stats(c,op);return s
def scores(p,name):
 a=[score(x) for x in p];(G/(name+'_scores.jsonl')).write_text(''.join(json.dumps(x,allow_nan=True)+'\n' for x in a));return a
def audit(p,s):
 for x,y in zip(p,s):
  for i in range(9):ind.decode(x,i)
  a=ind.independent(x['S'],x['H']);o=on.recount(x['S']);assert a['lag_counts']==o['lag_counts'] and a['opportunities']==o['opportunities']
  for k in ['b','C6','S2','E8','P8','flatness','bc','T_b','T_bc','EW_b','doubles']:
   assert (a[k] is None and y[k] is None) or abs(a[k]-y[k])<1e-8,(x['id'],k,a[k],y[k])
def sign(d):
 d=[x for x in d if x is not None and x!=0];return {'n':len(d),'positive':sum(x>0 for x in d),'negative':sum(x<0 for x in d),'p':float(binomtest(sum(x>0 for x in d),len(d),.5).pvalue) if d else 1.}
def tests(a,b):
 out=[]
 for metric in ['S2','E8']:
  diff=[x[metric]-y[metric] if x[metric] is not None and y[metric] is not None else None for x,y in zip(a,b)];z=sign(diff);z.update(metric=metric,missing=sum(v is None for v in diff),zeros=sum(v==0 for v in diff if v is not None));out.append(z)
 order=sorted(range(2),key=lambda i:out[i]['p']);last=0
 for rank,i in enumerate(order):last=max(last,min(1,(2-rank)*out[i]['p']));out[i]['holm']=last
 return out
def dist(vals,ref):
 v=sorted(x for x in vals if x is not None and math.isfinite(x));n=len(v)
 if not n:return {'n':0,'inside':False,'interval':None}
 l=v[math.ceil(.025*n)-1];h=v[math.ceil(.975*n)-1];return {'n':n,'interval':[l,h],'inside':l<=ref<=h}
def bootstrap(a,b):
 rng=random.Random(189300000);metrics=['S2','E8','P8','b','C6','flatness','bc','T_b','T_bc','EW_b'];out={}
 for m in metrics:
  groups=[[x[m]-y[m] for x,y in zip(a,b) if x['language']==lang and x[m] is not None and y[m] is not None] for lang in ['en','fi']];z=[]
  for _ in range(9999):
   draw=[v for g in groups for v in (rng.choice(g) for _ in g)];z.append(sum(draw)/len(draw) if draw else 0)
  z.sort();out[m]={'interval':[z[249],z[9749]],'paired_difference':'LR16 minus EX16','counts':[len(g) for g in groups]}
 return out
def freeze():
 clk('preparation start');p=json.loads((G/'historical_replay.jsonl').read_text().splitlines()[0]);a=score(p)
 n=node('null',[{'packet':p,'trial':189200000}],'null_rehearsal')[0];assert n['all_blocks_exact'] and n['all_histograms_exact'] and not score(n)['doubles'];audit([p],[a])
 assert tests([{'S2':i+1,'E8':.4} for i in range(32)],[{'S2':i,'E8':.2} for i in range(32)])[0]['holm']<.01
 z=bootstrap([dict(a,language='en')],[dict(a,language='en')]);json.dumps(z,allow_nan=False)
 critical=[k for k in range(17,33) if binomtest(k,32,.5).pvalue<=.005];k=min(critical);power=float(binom.sf(k-1,32,.9)+binom.cdf(32-k,32,.9));resolution=float(binomtest(32,32,.5).pvalue)
 assert power>=.8
 files=[digest(p) for p in sorted(R.rglob('*')) if p.is_file()]+[digest(P/x) for x in ['worker.cjs','replay107.py','rehearse.cjs','fixtures.cjs','independent.py','precheck.py','pipeline.py']]
 proto={'namespace':189000000,'pilot':balanced(189020000,32),'main':balanced(189100000,64),'pilot_rule':'two two-sided exact paired sign tests S2 and E8; omit zero differences and missing E8, Holm 2 at .01; all LR16 structures >=4, zero doubles, mechanics and forecast pass','main_rule':'64 paired; scalar/S2/E8 containments, structure floors 7, onset corners >=3, no doubles; marginal containments cohort only','law':'common clock plus chronological T=S^-1 composed U for live slots; expire <= t; after emission overwrite a mod16 with expiry t+16','sign_resolution':resolution,'binding_holm_critical_positive':k,'binding_power_p09':power,'pins':files,'scope':'synthetic only; no Eye inputs'}
 save('PROTOCOL.json',proto);(P/'PROTOCOL.sha256').write_text(digest(P/'PROTOCOL.json')['sha256']+'\n');save('PRECHECK.json',{'replay107':16,'independent_historical_counter':16,'independent_rehearsal_packets':16,'tiny_words':9841,'null_scoring_bootstrap_json':'PASS','statistics_fixture':'PASS','sign_resolution':resolution,'power':power,'dependencies_pinned':len(files)});clk('preparation and freeze checkpoint')
def verify():
 assert digest(P/'PROTOCOL.json')['sha256']==(P/'PROTOCOL.sha256').read_text().strip();p=json.loads((P/'PROTOCOL.json').read_text())
 for x in p['pins']:
  assert digest(P/x['path'])==x,x['path']
 return p
def pilot():
 p=verify();clk('pilot start');start=time.monotonic();jobs=[{'id':id,'trial':t,'stage':'pilot','detect':True} for t in p['pilot'] for id in ('LR16','EX16')];ps=node('batch',jobs,'pilot');ss=scores(ps,'pilot');save('PILOT_SEAL.json',{'packets':digest(G/'pilot_packets.jsonl'),'scores':digest(G/'pilot_scores.jsonl')});audit(ps[:16],ss[:16]);a=ss[::2];b=ss[1::2];ts=tests(a,b);hits={k:sum(x['hits'][k] is True for x in a) for k in card.THRESHOLDS};doubles=sum(x['doubles'] for x in a);secs=time.monotonic()-start;forecast=secs*3+1200;remaining=DEADLINE-time.time();advance=any(x['holm']<=.01 for x in ts) and min(hits.values())>=4 and doubles==0 and forecast<remaining
 save('PILOT.json',{'n_pairs':32,'tests':ts,'structure':hits,'doubles':doubles,'independent_pairs':8,'elapsed':secs,'forecast_main_validation_seconds':forecast,'remaining_seconds':remaining,'advance':advance,'main':'RELEASED' if advance else 'NOT_RUN'});clk('pilot sealed audited decision checkpoint')
def main():
 p=verify();assert json.loads((P/'PILOT.json').read_text())['advance'];clk('main start');jobs=[{'id':id,'trial':t,'stage':'main','detect':True} for t in p['main'] for id in ('LR16','EX16')];ps=node('batch',jobs,'main');ss=scores(ps,'main');save('MAIN_SEAL.json',{'packets':digest(G/'main_packets.jsonl'),'scores':digest(G/'main_scores.jsonl')});a=ss[::2];b=ss[1::2];audit(ps[:16],ss[:16]);rp=node('batch',jobs[:8],'main_replay');assert rp==ps[:8]
 c=card.summarize(a);structure={k:sum(x['hits'][k] is True for x in a) for k in card.THRESHOLDS};corner=lambda r:r['b']>=110.904 and r['S2']<=66;triple=lambda r:corner(r) and r['C6']>=32.5091324;onset=lambda r:triple(r) and r['E8'] is not None and r['E8']<=.227
 s2=dist([x['S2'] for x in a],66);e8=dist([x['E8'] for x in a],15/66);marg=[dist([x['marginals'][j] for x in a],v) for j,v in enumerate([4/66,34/66,.0104731083936,.495888678052])];num=sum(onset(x) for x in a);candidate=c['pass'] and s2['inside'] and e8['inside'] and min(structure.values())>=7 and num>=3 and sum(x['doubles'] for x in a)==0
 nulls=[]
 for i,q in enumerate(ps[::2][:8]):
  try:
   n=node('null',[{'packet':q,'trial':189200000+i}],'null_main_'+str(i))[0];nulls.append({'status':'PASS','trial':q['trial'],'free':1027-n['frozen_positions'],'changed':n['changed'],'rejections':sum(n['rejections']),'blocks':n['all_blocks_exact'],'histograms':n['all_histograms_exact'],'doubles':n['doubles']})
  except (subprocess.CalledProcessError,subprocess.TimeoutExpired) as e:nulls.append({'status':'INFEASIBLE_OR_CAP','trial':q['trial'],'reason':str(e)})
 rates=[sum(x['bins'][i] for x in a)/sum(x['opportunities'][i] for x in a) for i in range(5)]
 events={k:sum(v[k] for q in ps[::2] for v in q['lease']) for k in ['expired','collisions','refreshes']};events['guard']=sum(sum(q['repairs']) for q in ps[::2]);events['denominator_characters']=64*1027;events['rates_per_character']={k:events[k]/events['denominator_characters'] for k in ['expired','collisions','refreshes','guard']}
 out={'mechanics':events,'n_pairs':64,'card':c,'S2':s2,'E8':e8,'P8':dist([x['P8'] for x in a],9/29),'structure':structure,'corner':sum(corner(x) for x in a),'triple':sum(triple(x) for x in a),'onset':num,'onset_exact_15_66':sum(triple(x) and x['E8'] is not None and x['E8']<=15/66 for x in a),'marginals_cohort_only':marg,'D66_descriptive':dist([x['D66'] for x in a],.568639415451),'rates':rates,'doubles':sum(x['doubles'] for x in a),'languages':{lang:{'n':sum(x['language']==lang for x in a),'S2':dist([x['S2'] for x in a if x['language']==lang],66),'E8':dist([x['E8'] for x in a if x['language']==lang],15/66)} for lang in ['en','fi']},'bootstrap':bootstrap(a,b),'nulls':nulls,'independent_pairs':8,'replay_pairs':4,'candidate':candidate};verify();save('MAIN.json',out);clk('main validation checkpoint')
if __name__=='__main__':globals()[sys.argv[1]]()
