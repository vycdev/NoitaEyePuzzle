import json,random,hashlib,re,time,datetime,subprocess,sys,math,itertools,os
from pathlib import Path
from scipy.stats import binomtest,beta
from functools import lru_cache
P=Path('results/e4e5_masked_rise_structural_control_20261030'); G=P/'generated'; ROOT=Path('/Users/vycdev/code/NoitaEyePuzzle')
L=[98,102,117,101,136,123,118,119,113]; CUT=[24,24,24,5,9,5,20,20,20]; PAIRS=[(6,7),(6,8),(7,8)]
def clock(s):
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':s,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def canon(x):return json.dumps(json.loads(json.dumps(x)),sort_keys=True,ensure_ascii=False)
def pair(a,b,i,j,m,forced=None):
 d=0
 while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
 if forced is not None:d=forced
 if not 0<d<min(len(a),len(b)):return {'d':d,'bins':[[0,0],[0,0]],'lags':[]}
 bins=[[0,0],[0,0]];lags=[]
 for k in range(1,9):
  p=d+k
  if p>=min(len(a),len(b)) or p in m[i] or p in m[j]:continue
  z=(k-1)//4;bins[z][1]+=1
  if a[p]==b[p]:bins[z][0]+=1;lags.append(k)
 return {'d':d,'bins':bins,'lags':lags}
def masks(S,end,cuts):
 b=[set(range(c)) for c in cuts];return {'none':[set() for _ in S],'b':b,'bc':[b[i]|set(end[i]) for i in range(9)]}
def stats(S,end,cuts):
 out={}
 for name,m in masks(S,end,cuts).items():
  rows=[pair(S[i],S[j],i,j,m) for i,j in PAIRS];out[name]=rows
 return out
def qualify(x):return all(z[1]==4 for z in x['bins']) and x['bins'][0][0]<=1 and x['bins'][1][0]>=3
def eligible(x):return all(z[1]==4 for z in x['bins'])
def controls():
 toy=[[9,0,1,2,3,4,5,6,7,8],[9,1,1,0,3,0,5,0,0,0],[9,2,0,2,3,0,5,1,1,1]];m=[set() for _ in toy]
 assert [pair(toy[i],toy[j],i,j,m)['lags'] for i,j in [(0,1),(0,2),(1,2)]]==[[1,3,5],[2,3,5],[3,4,5]]
 a=[1]*20+[2]+list(range(10,30));b=[1]*20+[3]+list(range(40,60));
 for k in [1,5,6,7]:b[20+k]=a[20+k]
 empty=[set(),set()];r=pair(a,b,0,1,empty);assert r['bins']==[[1,4],[3,4]] and qualify(r)
 mask=[{0,1},set()];assert qualify(pair(a,b,0,1,mask))
 mask=[{21},set()];lost=pair(a,b,0,1,mask);assert lost['lags']==[5,6,7] and lost['bins']==[[0,3],[3,4]]
 distinct=pair([0]*30,[1]*30,0,1,empty,forced=1);assert distinct['bins']==[[0,4],[0,4]]
 rng=random.Random(576000987);hits=0
 for _ in range(1000):
  n=sum(rng.random()<.2 for _ in range(256));hits+=binomtest(n,256,.05,alternative='greater').pvalue<.01
 assert hits/1000>=.8
 save(P/'CONTROLS.json',{'hand_lags':[[1,3,5],[2,3,5],[3,4,5]],'toy_bins':r['bins'],'masked_lost':lost,'distinct':distinct,'positive_mask':[0,1],'measurement_power':hits/1000,'simulations':1000})
def eye():
 data=Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/eye_first_hazard_schema_safe_recount_20261030/generated/projection.json').read_bytes();assert len(data)==8165 and hashlib.sha256(data).hexdigest()=='f1d9db4b9c6799bb8f144a04cd97393dcd6a150eff821bab7104165ae951dc0d';S=json.loads(data)
 end=json.loads(Path('results/eye_leave_one_message_out_20261029/MASKS.json').read_text())[0]['original_endpoint_mask'];end=[end[str(i)] for i in range(9)];out={};counts=json.loads(Path('results/eye_occupancy_rise_jackknife_20261030/COUNTS.json').read_text())
 for name,m in masks(S,end,CUT).items():
  rows=[pair(S[i],S[j],i,j,m) for i,j in itertools.combinations(range(9),2)];total=[[sum(r['bins'][k][z] for r in rows) for z in (0,1)] for k in range(2)];assert total=={'none':[[4,144],[11,144]],'b':[[4,30],[8,36]],'bc':[[3,28],[5,28]]}[name]
  branch=[pair(S[i],S[j],i,j,m) for i,j in PAIRS];out[name]={'total':total,'branch':branch}
  original=counts[name]['pairs'];
  for (i,j),r in zip(PAIRS,branch):
   expected=next(x for x in original if x['i']==i and x['j']==j);assert r['bins']==[[z['events'],z['opportunities']] for z in expected['bins'][:2]]
 bc=out['bc']; e=bc['branch'][1]['bins'];remain=[[bc['total'][k][z]-e[k][z] for z in (0,1)] for k in range(2)];assert remain[1][0]*remain[0][1]<=remain[0][0]*remain[1][1];out['bc_without_E4E5']=remain;save(P/'EYE.json',out)
def books():
 out=[]
 for x in json.loads(Path('results/natural_sharing_spectrum_unplanted_20261030/SOURCES.json').read_text()):
  raw=(ROOT/x['path']).read_bytes();assert len(raw)==x['bytes'] and hashlib.sha256(raw).hexdigest()==x['sha256'];s=raw.decode('utf-8-sig');s=re.sub(r'^.*?\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n','',s,flags=re.I|re.S);s=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',s,flags=re.I)[0].upper();s=re.sub('[^A-Z]+' if x['language']=='en' else '[^A-ZÄÖÅ]+',' ',s).strip();assert hashlib.sha256(s.encode()).hexdigest()==x['normalized_sha256'];out.append((x,s))
 return out
def jobs(bs,n,base):
 out=[]
 for lang in ('en','fi'):
  pool=[x for x in bs if x[0]['language']==lang];alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if lang=='fi' else '')+' '
  for t in range(n):
   x,s=pool[t%len(pool)];seed=base+(0 if lang=='en' else 10000)+t;r=random.Random(seed);starts=[r.randrange(len(s)-v+1) for v in L];raw=[s[p:p+v] for p,v in zip(starts,L)];arms={}
   for name in ('OPEN20','OPEN9'):
    a=raw[:]
    for group,k in [(list(range(9)),2),([3,4,5,6,7,8],5),([4,6,7,8],9)]+([([6,7,8],20)] if name=='OPEN20' else [])+[([0,1,2],24)]:
     for i in group[1:]:a[i]=a[group[0]][:k]+a[i][k:]
    for group,k in [(list(range(9)),2),([3,4,5,6,7,8],5),([4,6,7,8],9),([0,1,2],24)]+([([6,7,8],20)] if name=='OPEN20' else []):assert all(a[i][:k]==a[group[0]][:k] for i in group)
    arms[name]=[[alphabet.index(c) for c in z] for z in a]
   out.append({'seed':seed,'book':x['book'],'language':lang,'starts':starts,'alphabet':len(alphabet),'arms':arms})
 return out
def generate(js,name):
 jp=G/(name+'_jobs.json');dest=G/(name+'_raw.jsonl');save(jp,js);subprocess.run(['node',str(P/'physical.cjs'),str(jp),str(dest)],check=True);return [json.loads(x) for x in dest.read_text().splitlines()]
def lcp(a,b):
 return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def compact(raw):
 out=[]
 for q in raw:
  arms={}
  for name,a in q['arms'].items():
   cuts=CUT if name!='OPEN9' else CUT[:6]+[9,9,9];arms[name]={'stats':stats(a['S'],a['endpoint'],cuts),'endpoint':a['endpoint'],'b_cuts':cuts,'plaintext_lcp':[lcp(a['pt'][i],a['pt'][j]) for i,j in itertools.combinations(range(9),2)],'ciphertext_lcp':[lcp(a['S'][i],a['S'][j]) for i,j in itertools.combinations(range(9),2)]}
  out.append({k:q[k] for k in ('seed','language','book','starts')}|{'arms':arms})
 return out
@lru_cache(maxsize=None)
def interval(k,n):
 return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def aggregate(rows,arm,mask):
 n=len(rows);sets=[r['arms'][arm]['stats'][mask] for r in rows];out={'n':n,'pairs':[]}
 for p in range(3):
  ar=[x[p] for x in sets];e=sum(eligible(x) for x in ar);k=sum(qualify(x) for x in ar);bins=[[sum(x['bins'][b][z] for x in ar) for z in (0,1)] for b in range(2)]
  out['pairs'].append({'bins':bins,'pooled_rates':[x[0]/x[1] if x[1] else None for x in bins],'zero_opportunity_groups':[sum(x['bins'][b][1]==0 for x in ar) for b in range(2)],'eligible':e,'events':k,'probability':k/n,'exact_95':interval(k,n),'conditional_probability':k/e if e else None})
 any_k=sum(any(qualify(x) for x in v) for v in sets);any_e=sum(any(eligible(x) for x in v) for v in sets)
 out['any']={'events':any_k,'probability':any_k/n,'exact_95':interval(any_k,n),'eligible':any_e,'conditional_probability':any_k/any_e if any_e else None}
 bins=[[sum(x['bins'][b][z] for ar in sets for x in ar) for z in (0,1)] for b in range(2)];out['pooled']={'bins':bins,'rates':[x[0]/x[1] if x[1] else None for x in bins]};return out
def factory():
 path=Path('results/k0_nat_all_books_transfer_completed_20261030/generated/main/raw.jsonl');data=path.read_bytes();assert hashlib.sha256(data).hexdigest()=='98da68d09bce05e98777d2be3065fdb3cea47e58018a9e711c7f95a10d320dc5';out=[]
 for line in data.splitlines():
  x=json.loads(line);end=[set() for _ in range(9)]
  for h in x['H']:
   end[h['i']].update(range(h['start'],h['end']));end[h['j']].update(range(h['other_start'],h['other_end']))
  end=[sorted(y) for y in end];a={'S':x['S'],'pt':x['pt'],'endpoint':end};out.extend(compact([{'seed':x['trial'],'language':x['language'],'book':x['book']['id'],'starts':[x['book']['start']],'arms':{'FACTORY':a}}]))
 assert len(out)==384;return out
def summary(rows,factoryrows):
 out={'main':{},'factory':{},'bootstrap':{}}
 for arm in ('OPEN20','OPEN9'):
  out['main'][arm]={m:aggregate(rows,arm,m) for m in ('none','b','bc')}
  out['main'][arm]['splits']={f'{key}:{val}':{m:aggregate([r for r in rows if r[key]==val],arm,m) for m in ('none','b','bc')} for key in ('language','book') for val in sorted({r[key] for r in rows})}
 out['factory']={m:aggregate(factoryrows,'FACTORY',m) for m in ('none','b','bc')};out['factory']['splits']={f'{key}:{val}':{m:aggregate([r for r in factoryrows if r[key]==val],'FACTORY',m) for m in ('none','b','bc')} for key in ('language','book') for val in sorted({r[key] for r in factoryrows})}
 rng=random.Random(576200000)
 for m in ('none','b','bc'):
  diffs={'designated':[],'any':[],'early_rate':[],'late_rate':[]}
  for _ in range(2000):
   sample=[rows[rng.randrange(len(rows))] for i in rows];aa=aggregate(sample,'OPEN20',m);bb=aggregate(sample,'OPEN9',m)
   diffs['designated'].append(aa['pairs'][1]['probability']-bb['pairs'][1]['probability']);diffs['any'].append(aa['any']['probability']-bb['any']['probability'])
   for i,k in enumerate(('early_rate','late_rate')):
    if aa['pooled']['rates'][i] is not None and bb['pooled']['rates'][i] is not None:diffs[k].append(aa['pooled']['rates'][i]-bb['pooled']['rates'][i])
  out['bootstrap'][m]={k:{'95_percentile':[sorted(v)[int(.025*(len(v)-1))],sorted(v)[int(.975*(len(v)-1))]]} for k,v in diffs.items() if v}
  for p,k in ((1,'designated'),(None,'any')):
   a=out['main']['OPEN20'][m];b=out['main']['OPEN9'][m];out['bootstrap'][m][k]['difference']=(a['pairs'][p]['probability']-b['pairs'][p]['probability']) if p is not None else (a['any']['probability']-b['any']['probability'])
  for i,k in enumerate(('early_rate','late_rate')):out['bootstrap'][m][k]['difference']=out['main']['OPEN20'][m]['pooled']['rates'][i]-out['main']['OPEN9'][m]['pooled']['rates'][i]
 bounds=out['main']['OPEN20']['bc']['any']['exact_95'];out['verdict']='OPENING_ONLY_ROUTINE' if bounds[0]>=.05 else 'OPENING_ONLY_RARE' if bounds[1]<.05 else 'UNRESOLVED';return out
if __name__=='__main__':
 clock('factory and summary begin');rows=json.loads((G/'main_rows.json').read_text()); f=factory();save(G/'factory_rows.json',f);a=summary(rows,f);save(P/'SUMMARY.json',a);clock('factory and summary complete')
 clock('replay begin');bs=books();js=json.loads((G/'main_jobs.json').read_text());chosen=[];seen=set()
 for j in js:
  if j['book'] not in seen:chosen.append(j);seen.add(j['book'])
 for j in js:
  if len(chosen)==16:break
  if j not in chosen:chosen.append(j)
 rr=generate(chosen,'replay');original={x['seed']:x for x in rows};rebuilt=compact(rr);assert canon(rebuilt)==canon([original[x['seed']] for x in rebuilt]);
 rebuilt_rows=json.loads(json.dumps(rows,ensure_ascii=False));rebuilt_factory=json.loads(json.dumps(f,ensure_ascii=False));b=summary(rebuilt_rows,rebuilt_factory);assert canon(a)==canon(b)
 save(P/'REPLAY.json',{'groups':16,'books':sorted(seen),'canonical_json_equal':True,'full_table_rebuild_equal':True});clock('replay complete')
