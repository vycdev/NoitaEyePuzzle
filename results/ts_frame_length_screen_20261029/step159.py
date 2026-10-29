import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import sys,json,hashlib,datetime,time,subprocess,math,statistics,random,importlib.util
from pathlib import Path
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent; G=O/'generated'; L2=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2'); OLD=L2/'results/marathon13_20261029'; START=datetime.datetime.fromisoformat('2026-10-29T15:17:56+00:00'); DEAD=START.timestamp()+9600
sys.path[:0]=[str(O),str(L2/'scripts')]
import independent as V,onset,shape,marathon8b_card_20261029 as C

def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc); z={'stage':stage,'utc':now.isoformat(),'elapsed':(now-START).total_seconds(),'basis':'UTC elapsed conservatively charged as awake; owner states Mac does not sleep'}
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True)
 if now.timestamp()>DEAD:raise RuntimeError('delivery reserve reached')
def read(p):return json.loads(Path(p).read_text())
def rows(p):
 with open(p) as f:return [json.loads(x) for x in f if x.strip()]
def save(p,x):Path(p).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def pin(p):
 p=Path(p);b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def env():
 e=os.environ.copy();e.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',PYTHONDONTWRITEBYTECODE='1');return e
def node(jobs,name):
 src=G/(name+'_jobs.json');out=G/(name+'_packets.jsonl');save(src,jobs)
 with (G/(name+'.log')).open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker.cjs'),'draw',str(src),str(out),str(DEAD)],env=env(),stdout=f,stderr=f,check=True,timeout=max(1,DEAD-time.time()))
 return rows(out)
def score(q):
 s=C.score(q)[0];o=onset.recount(q['S']);sh=shape.from_lags(o['lag_counts'],o['opportunities']);assert o['S2']==q['values']['S2'];s.update({k:q[k] for k in ['id','trial','control','book','language','h']});s.update({k:o[k] for k in ['S2','E8','P8','median_onset','pairs_with_returns','lag_counts','opportunities','bins']});s.update({k:sh[k] for k in ['shape','R_early','R_flat']});s.update(C6=q['values']['C6'],guards=sum(x['guards'] for x in q['trace']));return s
def eq(a,b):
 if isinstance(a,float) and isinstance(b,(int,float)):return abs(a-b)<1e-9
 if isinstance(a,dict) and isinstance(b,dict):return a.keys()==b.keys() and all(eq(a[k],b[k]) for k in a)
 if isinstance(a,list) and isinstance(b,list):return len(a)==len(b) and all(eq(x,y) for x,y in zip(a,b))
 return a==b
def precheck():
 clock('precheck start'); p=read(OLD/'protocol.json');assert pin(OLD/'protocol.json')['sha256']==(OLD/'protocol.sha256').read_text().strip()
 for x in p['pins']:assert pin(x['path'])==x
 for x in read(OLD/'PROVENANCE_ADDENDUM.json')['prefreeze_pin_omissions']:assert pin(x['actual']['path'])==x['actual'] and x['actual']['sha256']==x['step121_hash']
 manifest=read(OLD/'GENERATED_MANIFEST.json')['files']
 for name in ['confirm_packets.jsonl','confirm_scores.jsonl','confirm_jobs.json']:
  x=next(x for x in manifest if Path(x['path']).name==name);assert pin(x['path'])==x
 saved=rows(OLD/'generated/confirm_packets.jsonl')[:8]; jobs=[{k:q[k] for k in ['id','trial','control','stage']} for q in saved]; got=node(jobs,'precheck');assert got==saved
 sc=rows(OLD/'generated/confirm_scores.jsonl'); lookup={(s['id'],s['stage'] if 'stage' in s else 'confirm',s['trial'],s['control']):s for s in sc};checks=[]
 for q in got:
  ident=(q['id'],q['stage'],q['trial'],q['control']); s=lookup[ident]; qq={**q,'h':4};a=score(qq);a.pop('h');assert eq(a,s),ident
  for c,ptext,tr in zip(q['S'],q['pt'],q['trace']):
   dec,g,_=V.physical(q['key'],c,True);assert dec==ptext and g==tr['guards']
  lc,op=V.independent_lags(q['S']);assert lc==s['lag_counts'] and op==s['opportunities'];assert abs(V.expected_deviance(s['bins'],[sum(op[l:r]) for l,r in [(0,4),(4,8),(8,16),(16,32),(32,64)]])-s['shape'])<1e-9
  checks.append(list(ident))
 assert shape.fixtures()==read(OLD/'D66_HAND_FIXTURE.json')
 hand=read(OLD/'HAND_TS4.json'); out,g,states=V.physical(hand['key'],hand['input'],False);assert (out,g,states)==(hand['output'],hand['guards'],hand['states'])
 hp=G/'hand.json';subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker.cjs'),'hand',str(hp)],env=env(),check=True);assert read(hp)['TS4']==hand
 io=read(G/'precheck_packets.jsonl.IO.json'); closure=[pin(x) for x in io if Path(x).is_file() and str(G) not in x];closure += [pin(x) for x in [L2/'scripts/marathon8b_card_20261029.py',L2/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json',O/'independent.py',O/'onset.py',O/'shape.py',O/'worker.cjs']];save(O/'IMPORT_CLOSURE.json',closure)
 # Source pinned hand and generated histories: compositions of permutations are injective; guards move faces, not sites.
 for q in got:
  k=q['key']; assert len(set(k['read']))==len(k['read']);assert all(sorted(f)==list(range(83)) for f in k['fast'])
 save(O/'PRECHECK.json',{'status':'PASS','reference_protocol':pin(OLD/'protocol.json'),'source_pins':len(p['pins']),'lazy_addendum_pins':2,'hand_match':True,'rows':checks,'complete_packet_equality':True,'score_equality':True,'independent_scatter':True,'all_64_lags':True,'independent_D66':True,'bank_proof':'read sites are distinct; every fast table is a permutation, so their ordered composition is injective. History contains only previously decoded letters; guard changes the deck, not the site bank.','import_files':len(closure)})
 clock('precheck complete')
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  k=0 if base%9<3 else 1
  if len(a[k])<n//2:a[k].append(base)
  base+=1
 return [x for pair in zip(*a) for x in pair]
def freeze():
 clock('freeze'); assert read(O/'PRECHECK.json')['status']=='PASS'
 files=[O/x for x in ['step159.py','encoders.cjs','worker.cjs','independent.py','onset.py','shape.py','PRECHECK.json','IMPORT_CLOSURE.json']]
 z={'namespace':159000000,'pilot_trials':balanced(159020000,32),'main_trials':balanced(159100000,64),'H':[2,3,4,6],'reference':4,'seed_signs':159000001,'tests':'9999 fixed pseudorandom Rademacher vectors, two-sided plus-one p; Holm 3; alpha .01','pilot_gate':'absolute mean paired S2 difference >=5; Holm p < .01; each structure >=4/32; no mechanical failures','main_gate':'six published scalar intervals ranks 2/63, six structures >=7/64, no doubles, S2 contains 66; E8 interval contains 15/66; >=2 onset+shape','onset':'rounded E8 <= .227; sensitivity exact 15/66','shape_cutoff':shape.REGION,'zero_conventions':'E8 and rate ratios missing for zero denominator; log slope uses only nonzero lag counts and requires >=2 eligible lags; D66 zero primary counts is 1000000 and fails','bootstrap':'trial-cluster bootstrap, 9999 resamples seed 159000002, percentile 2.5/97.5','validation':'first eight manifest-order main trials per arm and control; first eight trial seeds replayed','code_and_precheck_pins':[pin(x) for x in files]}
 assert set(z['pilot_trials']).isdisjoint(z['main_trials']);assert {t%9 for t in z['pilot_trials']}==set(range(9));assert {t%9 for t in z['main_trials']}==set(range(9));save(O/'PROTOCOL.json',z);save(O/'PRECHECK_PASS.json',{'protocol':pin(O/'PROTOCOL.json'),'precheck':pin(O/'PRECHECK.json'),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});clock('freeze complete')
def generate(stage,arms,trials):
 clock(stage+' generation start');jobs=[{'id':'TS4','trial':t,'control':c,'stage':stage,'h':h} for t in trials for h in arms for c in [False,True]];qs=node(jobs,stage);assert len(qs)==len(jobs)
 for t in trials:
  group=[q for q in qs if q['trial']==t];assert len({q['source_hash'] for q in group})==1
  bases=[q['key'] for q in group if not q['control']];assert all(k==bases[0] for k in bases)
 ss=[score(q) for q in qs]; path=G/(stage+'_scores.jsonl');path.write_text(''.join(json.dumps(s)+'\n' for s in ss));save(O/(stage.upper()+'_SEAL.json'),{'packets':pin(G/(stage+'_packets.jsonl')),'scores':pin(path),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});clock(stage+' scores sealed');return qs,ss
def interval(a):
 a=sorted(x for x in a if x is not None);n=len(a)
 return {'n':n,'median':statistics.median(a) if n else None,'central95':[a[math.ceil(.025*n)-1],a[math.ceil(.975*n)-1]] if n else None}
def cell(s):
 ca=C.summarize(s);bins=[sum(x['bins'][i] for x in s) for i in range(5)];opp=[sum(sum(x['opportunities'][l:r]) for x in s) for l,r in [(0,4),(4,8),(8,16),(16,32),(32,64)]];rates=[a/b if b else None for a,b in zip(bins,opp)];S=interval([x['S2'] for x in s]);E=interval([x['E8'] for x in s]);D=interval([x['shape'] for x in s]);corner=lambda x:x['b']>=110.904 and x['S2']<=66;tri=lambda x:corner(x) and x['C6']>=32.5091324;on=lambda x:tri(x) and x['E8'] is not None and x['E8']<=.227
 joint=ca['pass'] and S['central95'][0]<=66<=S['central95'][1]; hits=sum(on(x) and x['S2']>0 and x['shape']<=shape.REGION for x in s)
 return {'card':ca,'S2':S,'E8':E,'D66':D,'corner':sum(map(corner,s)),'triple':sum(map(tri,s)),'onset':sum(map(on,s)),'onset_exact_15_66':sum(tri(x) and x['E8'] is not None and x['E8']<=15/66 for x in s),'onset_shape':hits,'shape_hits':sum(x['S2']>0 and x['shape']<=shape.REGION for x in s),'joint':joint,'candidate':joint and E['central95'] is not None and E['central95'][0]<=15/66<=E['central95'][1] and hits>=2,'bins':bins,'opportunities':opp,'rates':rates,'guards':sum(x['guards'] for x in s),'F_early':sum(bins[:2])/sum(bins[:4]) if sum(bins[:4]) else None,'F_late':bins[3]/sum(bins[:4]) if sum(bins[:4]) else None,'early_plateau':rates[0]/(sum(bins[1:4])/sum(opp[1:4])) if sum(bins[1:4]) else None,'log_rate_slope':slope(s)}
def slope(s):
 cnt=[sum(q['lag_counts'][i] for q in s) for i in range(32)];op=[sum(q['opportunities'][i] for q in s) for i in range(32)];v=[(i+1,math.log(c/n),n) for i,(c,n) in enumerate(zip(cnt,op)) if c and n]
 if len(v)<2:return None
 w=sum(z for _,_,z in v);mx=sum(x*z for x,y,z in v)/w;my=sum(y*z for x,y,z in v)/w;return sum(z*(x-mx)*(y-my) for x,y,z in v)/sum(z*(x-mx)**2 for x,y,z in v)
def tables(ss,arms):return {str(h):{str(c).lower():cell([s for s in ss if s['h']==h and s['control']==c]) for c in [False,True]} for h in arms}
def pilot():
 p=read(O/'PROTOCOL.json');qs,ss=generate('pilot',p['H'],p['pilot_trials']); rng=random.Random(p['seed_signs']);signs=[[rng.choice([-1,1]) for _ in range(32)] for i in range(9999)]; tests={}
 for h in [2,3,6]:
  d=[next(s['S2'] for s in ss if s['trial']==t and s['h']==h and not s['control'])-next(s['S2'] for s in ss if s['trial']==t and s['h']==4 and not s['control']) for t in p['pilot_trials']];obs=abs(sum(d));pv=(1+sum(abs(sum(a*b for a,b in zip(v,d)))>=obs for v in signs))/10000;tests[str(h)]={'mean':statistics.mean(d),'raw_p':pv}
 order=sorted(tests,key=lambda h:tests[h]['raw_p']);running=0
 for i,h in enumerate(order):running=max(running,min(1,(3-i)*tests[h]['raw_p']));tests[h]['holm_p']=running
 cells=tables(ss,p['H']);adv=[]
 for h in [2,3,6]:
  a=tests[str(h)]; ca=cells[str(h)]['false']['card'];a['structure_pass']=all(v['hits'][0]>=4 for v in ca['structure'].values());a['mechanical_pass']=ca['doubles']==0;a['advance']=abs(a['mean'])>=5 and a['holm_p']<.01 and a['structure_pass'] and a['mechanical_pass'];
  if a['advance']:adv.append(h)
 save(O/'PILOT.json',{'status':'PASS' if adv else 'TOO WEAK','tests':tests,'advancing':adv,'cells':cells});clock('pilot decision');return adv
def main(adv):
 p=read(O/'PROTOCOL.json');arms=[4]+adv;qs,ss=generate('main',arms,p['main_trials']);save(O/'MAIN.json',{'cells':tables(ss,arms),'arms':arms});clock('main aggregated');checks=[]
 for h in arms:
  for c in [False,True]:
   for q in [q for q in qs if q['h']==h and q['control']==c][:8]:
    for body,plain,tr in zip(q['S'],q['pt'],q['trace']):
     out,g,_=V.physical(q['key'],body,True,h);assert out==plain and g==tr['guards']
    s=next(x for x in ss if x['h']==h and x['trial']==q['trial'] and x['control']==c);v=V.measure(q,C.OPEN);assert all(eq(v[k],s[k]) for k in v);lag,opp=V.independent_lags(q['S']);assert lag==s['lag_counts'] and opp==s['opportunities'];assert abs(V.expected_deviance(s['bins'],[sum(opp[l:r]) for l,r in [(0,4),(4,8),(8,16),(16,32),(32,64)]])-s['shape'])<1e-9;checks.append([h,c,q['trial']])
 replayjobs=[{'id':'TS4','trial':t,'control':c,'stage':'main','h':h} for t in p['main_trials'][:8] for h in arms for c in [False,True]];replay=node(replayjobs,'replay');assert replay==qs[:len(replay)];save(O/'VALIDATION.json',{'independent_checks':checks,'replay_rows':len(replay),'replay_equal':True});clock('validation complete')
if __name__=='__main__':
 try:
  precheck();freeze();a=pilot()
  if a:main(a)
 except Exception as e:
  save(O/'STOP.json',{'status':'INCOMPLETE','error':repr(e),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});raise
