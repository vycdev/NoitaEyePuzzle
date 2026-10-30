import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import json,random,hashlib,re,time,datetime,subprocess,itertools,math
from pathlib import Path
from scipy.stats import beta,binomtest,binom
P=Path('results/lf4_opening_masked_rise_20261030');G=P/'generated'; L=[98,102,117,101,136,123,118,119,113]; PAIRS=[(6,7),(6,8),(7,8)]
START=1793347012 # 2026-10-30 07:56:52 UTC

def clock(s):
 now=time.time(); assert now-START<10800, 'BUDGET_STOP'; print(s,flush=True)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':s,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed':now-START})+'\n')
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
def canon(x):return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':'))
def books():
 out=[]
 for x in json.loads((P/'SOURCES.json').read_text()):
  p=Path(x['path']);p=p if p.exists() else Path('/Users/vycdev/code/NoitaEyePuzzle-lane8')/p
  raw=p.read_bytes();assert len(raw)==x['bytes'] and hashlib.sha256(raw).hexdigest()==x['sha256']
  s=raw.decode('utf-8-sig');s=re.sub(r'^.*?\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n','',s,flags=re.I|re.S);s=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',s,flags=re.I)[0].upper();s=re.sub('[^A-Z]+' if x['language']=='en' else '[^A-ZÄÖÅ]+',' ',s).strip();assert hashlib.sha256(s.encode()).hexdigest()==x['normalized_sha256'];out.append((x,s))
 return out
def jobs(bs,n,base):
 out=[]
 for lang in ('en','fi'):
  pool=[x for x in bs if x[0]['language']==lang];alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if lang=='fi' else '')+' '
  for t in range(n):
   x,s=pool[t%len(pool)];seed=base+(0 if lang=='en' else 10000)+t;r=random.Random(seed);starts=[r.randrange(len(s)-v+1) for v in L];raw=[s[p:p+v] for p,v in zip(starts,L)];arms={}
   for name in ('OPEN20','OPEN9'):
    a=raw[:];copy=[(list(range(9)),2),([3,4,5,6,7,8],5),([4,6,7,8],9)]+([([6,7,8],20)] if name=='OPEN20' else [])+[([0,1,2],24)]
    for group,k in copy:
     for i in group[1:]:a[i]=a[group[0]][:k]+a[i][k:]
    assert all(all(a[i][:k]==a[group[0]][:k] for i in group) for group,k in copy)
    cuts=[24,24,24,5,9,5]+([20]*3 if name=='OPEN20' else [9]*3)
    assert all(a[i][cuts[i]:]==raw[i][cuts[i]:] for i in range(9))
    arms[name]=[[alphabet.index(c) for c in z] for z in a]
   out.append({'seed':seed,'book':x['book'],'language':lang,'starts':starts,'alphabet':len(alphabet),'arms':arms})
 return out
def fork(a,b):
 for i,(x,y) in enumerate(zip(a,b)):
  if x!=y:return i
 return min(len(a),len(b))
def counter(a,b,ma,mb):
 d=fork(a,b);v=[[],[]]
 if d>0 and d<min(len(a),len(b)):
  for lag in range(1,9):
   p=d+lag
   if p<min(len(a),len(b)) and p not in ma and p not in mb:v[(lag-1)//4].append([lag,int(a[p]==b[p])])
 bins=[[sum(x[1] for x in z),len(z)] for z in v];eligible=all(z[1]==4 for z in bins);event=eligible and bins[0][0]<=1 and bins[1][0]>=3
 return {'fork':d,'bins':bins,'observations':v,'eligible':eligible,'event':event}
def row(q):
 result={}
 for name,c in q['carriers'].items():
  S=c['S'];cuts=[24,24,24,5,9,5]+([9]*3 if name.endswith('OPEN9') else [20]*3);b=[set(range(n)) for n in cuts];bc=[b[i]|set(c['endpoint'][i]) for i in range(9)];out={}
  for mask,m in [('none',[set() for _ in S]),('b',b),('bc',bc)]:out[mask]=[counter(S[i],S[j],m[i],m[j]) for i,j in PAIRS]
  result[name]={'stats':out,'endpoint':c['endpoint'],'cuts':cuts,'plaintext_lcp':[fork(c['pt'][i],c['pt'][j]) for i,j in itertools.combinations(range(9),2)],'ciphertext_lcp':[fork(S[i],S[j]) for i,j in itertools.combinations(range(9),2)]}
 return {k:q[k] for k in ('seed','book','language','starts')}|{'carriers':result}
def verdict(lo,hi):return 'OPENING_ONLY_ROUTINE_LF4' if lo>=.05 else 'OPENING_ONLY_RARE_LF4' if hi<.05 else 'UNRESOLVED_LF4'
def controls():
 a=[1]*20+[2]+list(range(10,30));base=[1]*20+[3]+list(range(40,60))
 def toy(hits,mask=set()):
  b=base[:]
  for lag in hits:b[20+lag]=a[20+lag]
  return counter(a,b,mask,set())
 tests={'positive':toy([1,5,6,7]),'two_early':toy([1,2,5,6,7]),'two_late':toy([1,5,6]),'masked_hit':toy([1,5,6,7],{21}),'identical':counter(a,a,set(),set()),'no_common_prefix':counter([0]*30,[1]*30,set(),set()),'distinct_tail':counter([9]*3+[0]*30,[9]*3+[1]*30,set(),set())}
 assert [tests[x]['event'] for x in tests]==[True,False,False,False,False,False,False]
 assert tests['masked_hit']['observations'][1]==[[5,1],[6,1],[7,1],[8,0]]
 # Hand union: b={0,1,2}, endpoints={2,5,7} => {0,1,2,5,7}.
 assert set(range(3))|{2,5,7}=={0,1,2,5,7}
 verdicts=[verdict(.06,.1),verdict(0,.04),verdict(.01,.06)];assert verdicts==['OPENING_ONLY_ROUTINE_LF4','OPENING_ONLY_RARE_LF4','UNRESOLVED_LF4'];assert json.loads(json.dumps(verdicts))==verdicts;table=' | '.join(verdicts);prose='; '.join(verdicts);assert all(v in table and v in prose for v in verdicts)
 rng=random.Random(584000987);threshold=next(k for k in range(257) if binom.sf(k-1,256,.05)<=.01);hits=sum(sum(rng.random()<.2 for i in range(256))>=threshold for j in range(1000));zero=sum(0>=threshold for j in range(1000));assert hits/1000>=.8 and zero==0
 save(P/'CONTROLS.json',{'fixtures':tests,'mask_union_expected':[0,1,2,5,7],'positive_mixture_power':hits/1000,'zero_rejections':zero,'threshold':threshold,'trials':1000,'verdict_rehearsal':{'json':verdicts,'table':table,'prose':prose}})
def generate(js,name):
 jp=G/(name+'_jobs.json');dest=G/(name+'_raw.jsonl');save(jp,js);subprocess.run(['node',str(P/'physical584.cjs'),str(jp),str(dest)],check=True);return [json.loads(s) for s in dest.read_text().splitlines()]
def ci(k,n,alpha=.05):return [float(beta.ppf(alpha/2,k,n-k+1)) if k else 0.,float(beta.ppf(1-alpha/2,k+1,n-k)) if k<n else 1.]
def aggregate(rs,carrier,mask):
 vals=[r['carriers'][carrier]['stats'][mask] for r in rs];n=len(vals);out=[]
 for j in range(3):
  v=[z[j] for z in vals];k=sum(x['event'] for x in v);e=sum(x['eligible'] for x in v);out.append({'bins':[[sum(x['bins'][i][z] for x in v) for z in (0,1)] for i in range(2)],'events':k,'eligible':e,'ci95':ci(k,n),'conditional':k/e if e else None})
 k=sum(any(x['event'] for x in z) for z in vals);e=sum(any(x['eligible'] for x in z) for z in vals)
 return {'n':n,'pairs':out,'any':{'events':k,'eligible':e,'ci95':ci(k,n),'conditional':k/e if e else None}}
def paired(rs,a,b,which):
 def flag(r,c):
  v=r['carriers'][c]['stats']['bc'];return any(x['event'] for x in v) if which=='any' else v[1]['event']
 t=[[0,0],[0,0]]
 for r in rs:t[int(flag(r,a))][int(flag(r,b))]+=1
 ab=t[1][0];ba=t[0][1];n=len(rs);ka=ab+t[1][1];kb=ba+t[1][1];ca=ci(ka,n,.025);cb=ci(kb,n,.025)
 return {'table_a_rows_b_columns':t,'discordant_a_only':ab,'discordant_b_only':ba,'exact_p':binomtest(ab,ab+ba,.5).pvalue if ab+ba else 1.,'difference':(ka-kb)/n,'simultaneous_95_difference_bounds':[ca[0]-cb[1],ca[1]-cb[0]],'interpretation':'UNRESOLVED' if ab+ba<10 else 'observed contrast; no equivalence claim'}
def summary(rows):
 cs=['K0_OPEN20','K0_OPEN9','TC6_OPEN20','TC6_OPEN9'];o={'all':{},'strata':{},'paired':{}}
 for c in cs:
  o['all'][c]={m:aggregate(rows,c,m) for m in ('none','b','bc')}
  o['strata'][c]={f'{key}:{val}':{m:aggregate([r for r in rows if r[key]==val],c,m) for m in ('none','b','bc')} for key in ('language','book') for val in sorted(set(r[key] for r in rows))}
 for a,b in [('TC6_OPEN20','K0_OPEN20'),('TC6_OPEN9','K0_OPEN9'),('TC6_OPEN20','TC6_OPEN9'),('K0_OPEN20','K0_OPEN9')]:
  o['paired'][a+' vs '+b]={w:paired(rows,a,b,w) for w in ('any','designated')}
 lo,hi=o['all']['TC6_OPEN20']['bc']['any']['ci95'];o['verdict']=verdict(lo,hi);return o
if __name__=='__main__':
 clock('controls start');controls();bs=books();clock('controls complete; pilot start');t=time.monotonic();pj=jobs(bs,8,584000000);pr=generate(pj,'pilot');assert len(pr)==16;save(G/'pilot_rows.json',[row(x) for x in pr]);seconds=time.monotonic()-t;forecast=seconds*32+60;save(P/'PILOT.json',{'status':'PASS' if forecast<=5400 else 'BUDGET_STOP','blocks':16,'seconds':seconds,'twice_main_plus_closeout_forecast_seconds':forecast,'all_nine_books':sorted(set(x['book'] for x in pj)),'independent_physical_and_inverse_all_messages':True});assert forecast<=5400;clock('pilot complete; main start');js=jobs(bs,128,584100000);raw=generate(js,'main');rows=[row(x) for x in raw];save(G/'main_rows.json',rows);clock('main complete; summary start');s=summary(rows);save(P/'SUMMARY.json',s);clock('summary complete; replay start');chosen=[];seen=set()
 for j in js:
  if j['book'] not in seen:chosen.append(j);seen.add(j['book'])
 for j in js:
  if len(chosen)==16:break
  if j not in chosen:chosen.append(j)
 (G/'empty_replay').mkdir();rr=generate(chosen,'empty_replay/replay');orig={x['seed']:x for x in raw};assert canon(rr)==canon([orig[x['seed']] for x in rr]);assert canon([row(x) for x in rr])==canon([row(orig[x['seed']]) for x in rr]);assert canon(s)==canon(summary(json.loads((G/'main_rows.json').read_text())));save(P/'REPLAY.json',{'blocks':16,'books':sorted(seen),'raw_packet_mask_equality':True,'event_equality':True,'table_rebuild':True,'empty_tree':True});clock('replay complete')
