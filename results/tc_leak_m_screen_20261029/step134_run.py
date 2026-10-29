import os,sys,json,hashlib,subprocess,time,datetime,pathlib,random,math,statistics
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
sys.dont_write_bytecode=True
O=pathlib.Path(__file__).resolve().parent;G=O/'generated';ROOT=O.parents[1];sys.path.insert(0,str(O));sys.path.insert(0,'/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts')
import step134_independent as V,step134_onset as onset,marathon8b_card_20261029 as C
from scipy.stats import beta
START=datetime.datetime.fromisoformat('2026-10-29T14:19:27+00:00');OPEN=[24,24,24,5,9,5,20,20,20]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,z):(O/n).write_text(json.dumps(z,indent=2,allow_nan=False)+'\n')
def rows(p):
 with p.open() as f:return [json.loads(x) for x in f]
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);e=(now-START).total_seconds();z={'stage':stage,'utc':now.isoformat(),'elapsed_seconds':e,'remaining_seconds':10800-e,'basis':'UTC elapsed; owner says Mac never sleeps'}
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True)
 if e>=9600:raise RuntimeError('delivery reserve reached')
 return e
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  k=0 if base%9<3 else 1
  if len(a[k])<n//2:a[k].append(base)
  base+=1
 return [x for pair in zip(*a) for x in pair]
levels={1:.066292153,2:.025507133,3:.015673386}
def cell(m,l):return dict(id=f'TC-m{m}-L{l}',m=m,level=l,c=levels[l])
def generate(stage,base,cs,n):
 clock(stage+' generation start');jobs=[dict(stage=stage,**c,trial=t) for t in balanced(base,n) for c in cs];src=G/(stage+'_jobs.json');dst=G/(stage+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n');env=os.environ.copy();env.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'));remaining=9600-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
 with (G/(stage+'.log')).open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'step134_worker.cjs'),str(src),str(dst),str(time.time()+remaining)],env=env,stdout=f,stderr=f,check=True,timeout=remaining)
 clock(stage+' generated');return rows(dst)
def score(stage,packets):
 clock(stage+' score start');out=[]
 with (G/(stage+'_scores.jsonl')).open('w') as f:
  for i,q in enumerate(packets):
   s=C.score(q)[0];s.update({k:q[k] for k in ['id','trial','m','level','c','language','book']});o=onset.recount(q['S']);assert o['S2']==q['values']['S2'];s.update(S2=o['S2'],C6=q['values']['C6'],E8=o['E8'],guards=sum(x['guards'] for x in q['trace']));out.append(s);f.write(json.dumps(s)+'\n')
   if i%128==127:clock(stage+' score '+str(i+1))
 clock(stage+' scored');return out
def structure(a):return {k:sum(x['hits'][k] is True for x in a) for k in C.THRESHOLDS}
def dist(v,target):
 a=sorted(x for x in v if x is not None);n=len(a)
 if not n:return {'n':0,'missing':len(v),'inside':False}
 lo=a[math.ceil(.025*n)-1];hi=a[math.ceil(.975*n)-1];return {'n':n,'missing':len(v)-n,'median':statistics.median(a),'central95':[lo,hi],'inside':lo<=target<=hi}
def ci(k,n):return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def summary(a):
 n=len(a);corner=lambda x:x['b']>=110.904 and x['S2']<=66;triple=lambda x:corner(x) and x['C6']>=32.5091324;onsetcorner=lambda x:corner(x) and x['E8'] is not None and x['E8']<=15/66
 counts={k:sum(f(x) for x in a) for k,f in [('corner',corner),('triple',triple),('onset_corner',onsetcorner),('exact_published_corner',lambda x:x['b']>=110.9041095890411 and x['S2']<=66),('exact_published_triple',lambda x:x['b']>=110.9041095890411 and x['S2']<=66 and x['C6']>=32.5091324)]};card=C.summarize(a);s2=dist([x['S2'] for x in a],66);e8=dist([x['E8'] for x in a],15/66);c6=dist([x['C6'] for x in a],32.5091324);st=structure(a);good=all(v>=math.ceil(n*.1) for v in st.values());return {'n':n,'counts':counts,'intervals_95':{k:ci(v,n) for k,v in counts.items()},'card':card,'S2':s2,'C6':c6,'E8':e8,'undefined_E8':sum(x['E8'] is None for x in a),'structure_hits':st,'structure_pass':good,'JOINT':card['pass'] and s2['inside'],'candidate':(counts['corner']>=6 or counts['triple']>=4) and good and not sum(x['doubles'] for x in a),'guards':sum(x['guards'] for x in a)}
def pilot():
 assert json.loads((O/'PRECHECK.json').read_text())['status']=='PRECHECK_PASS';clock('pilot start');t=time.monotonic();cs=[q for m in [12,20,24] for q in [cell(m,3),dict(id=f'UNIFORM-m{m}',m=m,level=0,c='uniform')]];p=generate('pilot',134020000,cs,64);s=score('pilot',p);tests={};rng=random.Random(134290002);passed=[]
 for m in [12,20,24]:
  a=[x for x in s if x['id']==f'TC-m{m}-L3'];b=[x for x in s if x['id']==f'UNIFORM-m{m}'];assert len(a)==len(b)==64 and all(x['trial']==y['trial'] for x,y in zip(a,b));pvals={}
  for k in ['b','C6']:
   dif=[x[k]-y[k] for x,y in zip(a,b)];obs=sum(dif);exceed=sum(sum(v if rng.getrandbits(1) else -v for v in dif)>=obs-1e-12 for _ in range(9999));pvals[k]=(exceed+1)/10000
  ta=structure(a);tb=structure(b);good=all(x>=7 for x in list(ta.values())+list(tb.values()));ok=good and all(x<.01 for x in pvals.values())
  tests[str(m)]={'paired_p':pvals,'tc_structure':ta,'control_structure':tb,'pass':ok};
  if ok:passed.append(m)
 seconds=time.monotonic()-t;forecast=seconds*len(passed)*3*128/(6*64);save('PILOT.json',{'tests':tests,'passed_m':passed,'reading':'PASS' if passed else 'PILOT STOP','seconds':seconds,'forecast_screen_seconds_from_pilot_throughput':forecast,'validation_reserve_seconds':1200});clock('pilot checkpoint');return passed
def main():
 passed=pilot()
 if not passed:return
 cs=[cell(m,l) for m in passed for l in [1,2,3]];p=generate('screen',134100000,cs,128);s=score('screen',p);seal={str((G/(f'screen_{k}.jsonl')).name):{'bytes':(G/(f'screen_{k}.jsonl')).stat().st_size,'sha256':sha(G/(f'screen_{k}.jsonl'))} for k in ['packets','scores']};save('SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':seal,'before_aggregate':True});clock('screen sealed before aggregate')
 out={}
 for c in cs:
  a=[x for x in s if x['id']==c['id']];assert len(a)==128;z=summary(a);z['language']={lang:summary([x for x in a if x['language']==lang]) for lang in ['en','fi']};z['leave_one_book_out']={str(book):summary([x for x in a if x['book']['id']!=book]) for book in sorted({x['book']['id'] for x in a})};out[c['id']]=z
 ordered=sorted(cs,key=lambda c:(-out[c['id']]['counts']['triple'],-out[c['id']]['counts']['corner'],c['level'],c['m']));save('SCREEN.json',{'status':'SEALED_AGGREGATED','cells':out,'ranking':[x['id'] for x in ordered],'reading':'SCREEN CANDIDATE' if any(x['candidate'] for x in out.values()) else 'NO SCREEN CANDIDATE','selection_warning':'descriptive nine-cell maximum, not confirmed'});clock('screen aggregate checkpoint')
 validate(p,s,cs)
def validate(p,s,cs):
 clock('validation start');scores={(x['id'],x['trial']):x for x in s};chosen=[]
 for c in cs:chosen += [x for x in p if x['id']==c['id']][:4]
 rec=[];windows=[];mx=0
 for q in chosen:
  assert V.decode(q)==q['pt'];v=V.measure(q,OPEN);r=scores[q['id'],q['trial']]
  for k in v:
   assert (v[k] is None)==(r[k] is None)
   if v[k] is not None:
    d=abs(v[k]-r[k]);mx=max(mx,d);assert d<=1e-9,(k,d)
  assert len(q['S'])==9 and list(map(len,q['S']))==[98,102,117,101,136,123,118,119,113];assert [V.lcp(q['S'][i],q['S'][j]) for i in range(9) for j in range(i+1,9)]==json.loads((O/'PROTOCOL.json').read_text())['inherited_source_encoder_framing_statistics_pins']['framing']['prefix'];assert all(0<=v<83 for a in q['S'] for v in a);rec.append({'id':q['id'],'trial':q['trial']})
  if len(windows)<8:
   w=V.equal_windows(q,OPEN);assert w['equal_window_pairs']>0 and w['different_state_pairs']>0;windows.append({'id':q['id'],'trial':q['trial'],**w})
 assert len(windows)==8
 # First packet of eight distinct cells, or cycle through available cells if fewer.
 replays=[next(x for x in p if x['id']==cs[i%len(cs)]['id'] and x['trial']==balanced(134100000,128)[i//len(cs)]) for i in range(8)]
 jobs=[{k:q[k] for k in ['stage','id','m','level','c','trial']} for q in replays];src=G/'validation_replay_jobs.json';dst=G/'validation_replay_packets.jsonl';src.write_text(json.dumps(jobs)+'\n');env=os.environ.copy();env.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'));remaining=9600-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds();subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'step134_worker.cjs'),str(src),str(dst),str(time.time()+remaining)],env=env,check=True,timeout=remaining);assert rows(dst)==replays
 save('VALIDATION.json',{'status':'PASS','every_packet_roundtripped':len(p),'independent_packets':len(rec),'per_cell':4,'max_scalar_error':mx,'receipts':rec,'fixed_action_windows':windows,'seed_replays':[{'id':q['id'],'trial':q['trial']} for q in replays]});clock('validation PASS')
if __name__=='__main__':main()
