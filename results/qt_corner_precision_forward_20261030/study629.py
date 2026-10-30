import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[x]='1'
import collections,json,pathlib,sys,datetime
import numpy as np
from scipy.stats import beta
from measure629 import score,BINS
from inverse_reference629 import codec
from slow_reference629 import recount
from stat629 import consume,render
D=pathlib.Path(__file__).resolve().parent;G=D/'generated'
def save(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def read(p):return [json.loads(x) for x in p.open() if x.strip()]
def jobs(base,n,stage):
 out=[];counts={'en':0,'fi':0};t=base
 while len(out)<n:
  lang='en' if t%9<3 else 'fi'
  if counts[lang]<n//2:out.append(t);counts[lang]+=1
  t+=1
 return {'stage':stage,'trials':out}
def interval(k,n):return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def analyze(rows, bootstrap=10000):
 by={(r['trial'],r['id']):r for r in rows};trials=sorted(t for t,c in by if c=='K0');assert len(rows)==2*len(trials) and all((t,'QT_TC6_3') in by for t in trials)
 counts=[0]*4;discord={'C':{'K0_only':[],'QT_only':[]},'J':{'K0_only':[],'QT_only':[]}}
 for t in trials:
  k,q=by[t,'K0'],by[t,'QT_TC6_3'];assert k['book']==q['book'] and k['language']==q['language'];counts[int(k['C'])+2*int(q['C'])]+=1
  for metric in discord:
   if k[metric]!=q[metric]:discord[metric]['QT_only' if q[metric] else 'K0_only'].append(t)
 verdict=consume(counts);summ={}
 for cell in ('K0','QT_TC6_3'):
  for lang in ('en','fi'):
   group=[r for r in rows if r['id']==cell and r['language']==lang];n=len(group)
   if not n:continue
   num=[sum(r['lag_counts'][i] for r in group) for i in range(64)];den=[sum(r['opportunities'][i] for r in group) for i in range(64)]
   def quant(k):return [float(x) for x in np.quantile([r[k] for r in group if r[k] is not None],[0,.25,.5,.75,1])]
   summ[cell+'_'+lang]={'n':n,'floor_hits':{k:sum(r['hits'][k] for r in group) for k in group[0]['hits']},'J':sum(r['J'] for r in group),'C':sum(r['C'] for r in group),'C_exact_interval_iid_only':interval(sum(r['C'] for r in group),n),'doubles_blocks':sum(r['doubles']>0 for r in group),'offset_range':quant('max_offsets'),'S2_range':quant('S2'),'E8_range':quant('E8') if any(r['E8'] is not None for r in group) else None,'E8_undefined':sum(r['E8'] is None for r in group),'occupancy':[{'hits':sum(num[a:b]),'opportunities':sum(den[a:b]),'rate':sum(num[a:b])/sum(den[a:b]) if sum(den[a:b]) else None} for a,b in BINS]}
 rng=np.random.default_rng(629500000);strata=collections.defaultdict(list)
 for t in trials:
  k,q=by[t,'K0'],by[t,'QT_TC6_3'];strata[(k['language'],str(k['book']['id'] if isinstance(k['book'],dict) else k['book']))].append((int(q['C'])-int(k['C']),int(q['J'])-int(k['J'])))
 boot=np.zeros((bootstrap,2))
 for v in strata.values():
  a=np.array(v);boot+=a[rng.integers(0,len(a),(bootstrap,len(a)))].sum(axis=1)
 boot/=len(trials)
 diffs={'C':(counts[2]-counts[1])/len(trials),'J':sum(int(by[t,'QT_TC6_3']['J'])-int(by[t,'K0']['J']) for t in trials)/len(trials),'C_bootstrap95':[float(x) for x in np.quantile(boot[:,0],[.025,.975])],'J_bootstrap95':[float(x) for x in np.quantile(boot[:,1],[.025,.975])]}
 return {'n':len(trials),'counts_neither_K0only_QTonly_both':counts,'decision':verdict,'discordances':discord,'differences':diffs,'groups':summ,'bootstrap':'10000 paired complete blocks, stratified by language and fixed book; conditional descriptive only'}
def writestudy(rows,dest):
 dest.mkdir(parents=True,exist_ok=True);out=analyze(rows);save(dest/'summary.json',out);j,m=render(out['counts_neither_K0only_QTonly_both']);(dest/'decision.json').write_text(j);(dest/'report.md').write_text(m+'\n```json\n'+json.dumps(out,indent=2,sort_keys=True)+'\n```\n');return out
def scan(stage,slow=False):
 qs=read(G/stage/'packets.jsonl'); groups=collections.defaultdict(dict);rows=[]
 for q in qs:
  for p,c in zip(q['pt'],q['S']):assert codec(q['key'],p)[0]==c and codec(q['key'],c,True)[0]==p
  r=score(q)
  if slow:
   for k,v in recount(q['S'],q['H']).items():assert r[k]==v,(q['trial'],q['id'],k)
  groups[q['trial']][q['id']]=q;rows.append(r)
 for trial,g in groups.items():
  assert set(g)=={'K0','QT_TC6_3'};a,b=g['K0'],g['QT_TC6_3'];assert a['source_hash']==b['source_hash'] and a['pt']==b['pt']
  for k in ('deck','read','S','core_pairs'):assert a['key'][k]==b['key'][k],(trial,k)
  assert all(y==x[:6] for x,y in zip(a['key']['tapes'],b['key']['tapes']))
 save(G/stage/'rows.json',rows);return rows
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='jobs':
  stage=sys.argv[2];base,n=(629000000,16) if stage=='pilot' else (629100000,256);p=G/stage;p.mkdir(exist_ok=True);save(p/'jobs.json',jobs(base,n,stage))
 elif mode=='scan':
  stage=sys.argv[2];rows=scan(stage,stage=='pilot');out=writestudy(rows,G/stage/'tables');print(json.dumps({'blocks':out['n'],'counts':out['counts_neither_K0only_QTonly_both'],'verdict':out['decision']}))
