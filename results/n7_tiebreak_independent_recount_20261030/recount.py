import os
for v in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']: os.environ[v]='1'
import json, math, itertools, statistics, time
from pathlib import Path
from fractions import Fraction as F
from scipy.stats import binom, beta
import numpy as np
D=Path(__file__).resolve().parent
SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/language_prior_tiebreak_conditional_n7_20261030')
P=list(itertools.permutations(range(3)))
def load(p): return json.loads(Path(p).read_text())
def dump(x): return json.dumps(json.loads(json.dumps(x)),sort_keys=True)
def eq(a,b): return dump(a)==dump(b)
def checkpoint(stage):
 with (D/'CHECKPOINTS.jsonl').open('a') as f: f.write(json.dumps({'stage':stage,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'monotonic':time.monotonic()})+'\n')
def tree(text):
 out=[]
 for i in range(9):
  for j in range(i+1,9):
   n=0
   for x,y in zip(text[i],text[j]):
    if x!=y: break
    n+=1
   out.append(n)
 return out
def openings(p):
 r=[0]*9;k=0
 for i in range(9):
  for j in range(i+1,9):
   r[i]=max(r[i],p['prefix'][k]);r[j]=max(r[j],p['prefix'][k]);k+=1
 return r
def split(s,lens):
 out=[];i=0
 for n in lens: out.append(s[i:i+n]);i+=n
 return out
def likelihood(p, text, model=None):
 # Enumerate latent motif positions, overwritten fork child, and names;
 # source columns are summed exactly; Markov source uses forward elimination.
 if not eq(tree(text),p['prefix']): return F(0) if model is None else 0.
 op=openings(p); lens=p['lengths']; forks={t:c for t,g,c in p['forks']}
 choices={2:[[0,1,2]],3:[[3],[5]],4:[[4]],5:[[6],[7],[8]]}
 rational=model is None
 tables=None if rational else [np.exp2(np.array(x)) for x in model['log2_tables']]
 from functools import lru_cache
 @lru_cache(None)
 def column(t, observed):
  children=forks.get(t,[]); parents={b:i for i,c in enumerate(children) for b in c}
  assignments=list(itertools.permutations(range(3),len(children))) if children else [()]
  vals=[]
  for base in range(3):
   z=F(0) if rational else 0.
   for assignment in assignments:
    q=F(1) if rational else 1.
    for b in observed:
     x=assignment[parents[b]] if b in parents else base
     if t<=op[b]: q*=int(x==text[b][t])
     else: q*= (F(22,25) if x==text[b][t] else F(3,50)) if rational else (.88 if x==text[b][t] else .06)
    z+=q
   vals.append(z/len(assignments))
  return vals
 def wordprob(seq,perm):
  if rational: return F(1,3**len(seq))
  q=1.;ctx=0
  for t,x in enumerate(seq):
   code=3*ctx+perm[x];q*=tables[min(t,len(tables)-1)][code];ctx=code%3**min(len(tables)-1,t+1)
  return q
 total=F(0) if rational else 0.
 for perm in (P[:1] if rational else P):
  early=[]
  for t in range(6):
   vals=[F(0) if rational else 0. for _ in range(3)]
   for child in choices.get(t,[[]]):
    if child and len({text[b][t] for b in child})!=1: continue
    v=column(t,tuple(b for b in range(9) if b not in child))
    w=(wordprob([text[child[0]][t]],perm)/len(choices[t])) if child else 1
    for x in range(3): vals[perm[x]]+=v[x]*w
   early.append(vals)
  for m in range(p['motif_min'],p['motif_max']+1):
   ranges=[range(op[b]+1,lens[b]-m-off+1) for b,off in zip((1,2),p['motif_offsets'])]
   denom=len(ranges[0])*len(ranges[1])*3*(p['motif_max']-p['motif_min']+1)
   for s1,s2 in itertools.product(*ranges):
    cells=[[] for _ in range(m)]; mapped=set()
    for b,s,off in zip((1,2),(s1,s2),p['motif_offsets']):
     for shift in (0,off):
      for j in range(m): cells[j].append((b,s+shift+j));mapped.add((b,s+shift+j))
    for child in range(3):
     groups=[{text[b][t] for b,t in c if (b,t)!=(child,6)} for c in cells]
     if any(len(g)!=1 for g in groups):continue
     motif=[next(iter(g)) for g in groups]
     emissions=early[:]
     for t in range(6,max(lens)):
      obs=tuple(b for b in range(9) if t<lens[b] and (b,t) not in mapped and (b,t)!=(child,6))
      v=column(t,obs); vals=[0]*3
      for x in range(3):vals[perm[x]]=v[x]
      emissions.append(vals)
     if rational:
      evidence=math.prod(sum(v)/3 for v in emissions)
     else:
      state={():1.}
      for e in emissions:
       new={}
       for context,q in state.items():
        code=0
        for x in context:code=3*code+x
        tab=tables[min(len(context),len(tables)-1)]
        for x in range(3):
         c=(context+(x,))[-(len(tables)-1):];new[c]=new.get(c,0.)+q*tab[3*code+x]*e[x]
       state=new
      evidence=sum(state.values())
     total+=evidence*wordprob(motif,perm)*wordprob([text[child][6]],perm)/denom
 return total if rational else total/6

def canon(xs):
 d={};out=[]
 for x in xs:
  if x not in d:d[x]=len(d)
  out.append(d[x])
 return out
def classify(rows,truth):
 best=max(r['a'] for r in rows); top=[r for r in rows if r['a']==best]; truthrow=next(r for r in rows if eq(r['text'],truth));
 dist=[min(sum(x!=p[y] for x,y in zip(truth,r['text'])) for p in P) for r in top]
 material=truthrow['a']==best and any(50*d>len(truth) for d in dist)
 return top,truthrow,dist,material

def pb(widths):
 probs=[F(1)]
 for w in widths:
  q=F(1,w); nxt=[F(0)]*(len(probs)+1)
  for i,x in enumerate(probs):nxt[i]+=x*(1-q);nxt[i+1]+=x*q
  probs=nxt
 return [sum(probs[k:]) for k in range(len(probs)+1)]
def control():
 # Expectations are declared before any control is evaluated.
 expected={'known_tie':'material, rival wins','unique':'not material','binomial_5_4':0.1875,'binomial_15_8':0.5,'binomial_40_28':0.008294501687487355}
 a=[0,1,2]*42; a=a[:125]; b=a.copy();b[0:4]=[1,2,0,2]
 rows=[{'text':a,'a':F(1),'b':1.},{'text':b,'a':F(1),'b':2.}]
 top,tr,dist,mat=classify(rows,a)
 checks={'known_tie':{'expected':expected['known_tie'],'actual':'material, rival wins' if mat and max(rows,key=lambda x:x['b']) is rows[1] else 'FAIL'},'unique':{'expected':expected['unique'],'actual':'not material' if not classify([rows[0],dict(rows[1],a=F(1,2))],a)[3] else 'FAIL'}}
 for n,k in [(5,4),(15,8),(40,28)]:
  actual=float(pb([2]*n)[k]); scipy_value=float(binom.sf(k-1,n,.5)); target=expected[f'binomial_{n}_{k}']; checks[f'binomial_{n}_{k}']={'expected':target,'scipy':scipy_value,'actual':actual,'pass':abs(actual-scipy_value)<1e-14 and abs(actual-target)<1e-14}
 assert all(x.get('pass',eq(x['expected'],x['actual'])) for x in checks.values())
 (D/'CONTROLS.json').write_text(json.dumps(checks,indent=2));checkpoint('controls_pass')

def recount():
 model=load(SRC/'generated/language_model.json'); selection=load(SRC/'POWER_POS_SELECTION.json'); hist=load(SRC/'HISTORICAL_CALIBRATION_IMPORT.json')['stems']; recorded=load(SRC/'STAGE1.json'); result={};differences=[]
 for group,stems in [('POS',[x['stem'] for x in selection['candidates']]),('CALIBRATION',hist)]:
  out=[]
  for index,stem in enumerate(stems):
   base=SRC/'generated/solver'; packet=load(base/(stem+'.input.json'));cat=load(base/(stem+'.catalogue.json'));ans=load(SRC/'generated/evaluator'/(stem+'.answer.json'));truth=canon(itertools.chain.from_iterable(ans['plaintext']));p=packet['params'];rows=[]
   for c in cat['classes']:
    text=split(c['plaintext'],p['lengths']); mass=F(c['class_mass']);a=mass*likelihood(p,text); rows.append({'text':c['plaintext'],'a':a,'mass':mass,'plain':text})
   top,tr,dist,material=classify(rows,truth)
   if group=='POS':
    exp=selection['candidates'][index]; reason='material_tie' if material else 'strict_A_miss' if tr['a']!=max(r['a'] for r in rows) else 'untied' if len(top)==1 else 'nonmaterial_tie'
    if not eq(reason,exp['reason']) or not eq(len(top),exp['tie']['width']) or not eq(dist,exp['tie']['distances']):differences.append([stem,'classification',reason,len(top),dist])
   item={'stem':stem,'material':material,'width':len(top),'distances':dist}
   if material:
    for r in rows:
     v=likelihood(p,r['plain'],model);r['b']=math.log2(float(r['mass']))+math.log2(v) if v else -math.inf
    winner=max(range(len(rows)),key=lambda i:rows[i]['b']);win=rows[winner] is tr; margin=min(tr['b']-r['b'] for r in top if r is not tr)
    item.update(win=win,margin_bits=margin,winner=winner,chance=str(F(1,len(top))))
    prior=next(x for x in recorded['samples'][group]['rows'] if x['stem']==stem)
    if not eq(win,prior['win']) or abs(margin-prior['margin_bits'])>1e-9 or not eq(len(top),prior['width']):differences.append([stem,'B2',win,margin,prior['win'],prior['margin_bits']])
   out.append(item)
  result[group]=out; checkpoint(group+'_recount')
 result['differences']=differences
 (D/'RECORDS.json').write_text(json.dumps(result,indent=2,allow_nan=False)); print('differences',differences,flush=True)

if __name__=='__main__':
 import sys
 if sys.argv[1]=='controls':control()
 elif sys.argv[1]=='recount':recount()

def tables(records):
 from scipy.stats import binom
 result={};
 for name in ('POS','CALIBRATION'):
  items=[r for r in records[name] if r['material']]; widths=[r['width'] for r in items]; wins=sum(r['win'] for r in items); tail=pb(widths); margins=[r['margin_bits'] for r in items]
  result[name]={'draws':len(records[name]) if name=='POS' else 32,'ties':len(items),'wins':wins,'width_counts':{str(w):widths.count(w) for w in sorted(set(widths))},'expectation':str(sum(F(1,w) for w in widths)),'p_exact':str(tail[wins]),'p':float(tail[wins]),'margin_mean':statistics.mean(margins),'margin_quantiles':np.quantile(margins,[0,.25,.5,.75,1]).tolist()}
 widths=[r['width'] for r in records['POS'] if r['material']]; tail=pb(widths);critical=next(k for k,v in enumerate(tail) if v<F(1,100));result['prediction']={'critical':critical,'power':float(binom.sf(critical-1,len(widths),sum(r['win'] for r in records['POS'] if r['material'])/len(widths)))}
 # Repeated ordered observed schedule; smallest n, checked sequentially. Exact
 # integer common-denominator PB convolution gives strict rational thresholds.
 rates=[.55,.60,.65,.70,.75]; found={}; found2={}
 def run(schedule,found):
  coeff=[1]; denom=1
  for n in range(1,10001):
   w=schedule[(n-1)%len(schedule)]; new=[0]*(n+1)
   for k,x in enumerate(coeff): new[k]+=x*(w-1);new[k+1]+=x
   coeff=new;denom*=w; s=0;crit=n+1
   for k in range(n,-1,-1):
    s+=coeff[k]
    if s*100<denom:crit=k
    else:break
   for rate in rates:
    if str(rate) not in found:
     power=float(binom.sf(crit-1,n,rate))
     if power>=.8:found[str(rate)]={'n':n,'critical':crit,'power':power,'null_tail_fraction':str(F(sum(coeff[crit:]),denom))}
   if len(found)==len(rates):break
  assert len(found)==len(rates)
 run(widths,found);run([2],found2)
 low=float(beta.ppf(.025,40,49));high=float(beta.ppf(.975,41,48)); tie=40/88
 # The POS draw interval, including collection overhead, is measured from the
 # first draw start to the last selection checkpoint in step 531.
 clock=[json.loads(x) for x in (SRC/'CLOCK.jsonl').read_text().splitlines()]; starts=[x for x in clock if x['stage']=='POWER_POS_draw']; finish=load(SRC/'STAGE1.json')['checkpoint']['awake_seconds'];seconds=(finish-starts[0]['awake_seconds'])/88
 for rows in (found,found2):
  for x in rows.values():
   n=x['n'];x['draws_at_observed_rate']=n/tie;x['draws_cp95_range']=[n/high,n/low];x['hours_at_observed_rate']=n/tie*seconds/3600;x['hours_cp95_range']=[n/high*seconds/3600,n/low*seconds/3600]
 result['power_curve']={'schedule':'repeat 40 POS widths in observed order','observed':found,'all_width_2':found2,'tie_rate':tie,'tie_rate_cp95':[low,high],'seconds_per_draw':seconds,'timing':'531 first POS draw through stage1 checkpoint, including collection, sealing, B2 rescoring and grading; excludes fixed startup and calibration; extrapolation only'}
 return result

def write_tables():
 data=load(D/'RECORDS.json');out=tables(data);(D/'TABLES.json').write_text(json.dumps(out,indent=2));checkpoint('power_curve')
 # Rebuild from records into empty task-local generated directory and compare
 # both values through normalized JSON round trips.
 outdir=D/'generated/rebuild';outdir.mkdir(parents=True,exist_ok=False)
 rebuilt=tables(load(D/'RECORDS.json'));(outdir/'TABLES.json').write_text(json.dumps(rebuilt,indent=2))
 ok=eq(load(D/'TABLES.json'),load(outdir/'TABLES.json'));(D/'REBUILD.json').write_text(json.dumps({'normalized_json_match':ok},indent=2));assert ok;checkpoint('rebuild')
if __name__=='__main__' and sys.argv[1]=='tables':write_tables()
