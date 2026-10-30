"""JSON and Markdown descriptive consumers; no external scoring imports."""
import collections,json,math,pathlib
import numpy as np
from depth673 import H,calibrate
from counters673 import FLOORS
SCOPES=('all','en','fi');ARMS=('R_8_0','K0')
def quant(v,p):
 a=sorted(math.inf if x=='INF' else x for x in v if x is not None)
 if not a:return None
 x=a[max(0,min(len(a)-1,math.ceil(p*len(a))-1))];return 'INF' if x==math.inf else x
def stats(xs):return {'n':len(xs),'missing':sum(x is None for x in xs),'infinite':sum(x=='INF' for x in xs),**{name:quant(xs,p) for name,p in [('q025',.025),('median',.5),('q975',.975)]}}
def summary(rows,indices=None):
 out={}
 for scope in SCOPES:
  out[scope]={}
  for arm in ARMS:
   group=[r for r in rows if r['id']==arm and (scope=='all' or r['language']==scope)];corners=[r for r in group if r['group_corner']]
   out[scope][arm]={'n':len(group),'books':dict(sorted(collections.Counter(str(r['book']['id']) for r in group).items())),'floor_hits':{f:sum(r['hits'][f] for r in group) for f in FLOORS},'joint':sum(r['joint'] for r in group),'corners':len(corners),'doubles':sum(r['doubles'] for r in group),'conflicts':sum(r['triangle_failures']>0 for r in group),'UNKNOWN':sum(r['closure_status']=='UNKNOWN' for r in group),'features':{f:{'overall':stats([r[f] for r in group]),'corners':stats([r[f] for r in corners])} for f in (*H,'S2')}}
 by={(r['trial'],r['id']):r for r in rows};trials=sorted({r['trial'] for r in rows});assert len(by)==2*len(trials) and all((t,a) in by for t in trials for a in ARMS)
 strata=collections.defaultdict(list)
 for t in trials:
  a,b=(by[t,k] for k in ARMS);assert a['language']==b['language'] and a['book']==b['book'];strata[a['language'],a['book']['id']].append(t)
 if indices is None:
  rng=np.random.default_rng(673330000);indices={f'{l}:{b}':rng.integers(0,len(ts),size=(2000,len(ts))).tolist() for (l,b),ts in sorted(strata.items())}
 paired={}
 for scope in SCOPES:
  paired[scope]={}
  for feature in ('joint','group_corner'):
   selected=[(k,ts) for k,ts in sorted(strata.items()) if scope=='all' or k[0]==scope];num=sum(len(ts) for _,ts in selected)
   if not num:paired[scope][feature]=None;continue
   values=[];observed=[]
   for (l,b),ts in selected:
    d=np.array([int(by[t,'R_8_0'][feature])-int(by[t,'K0'][feature]) for t in ts]);observed.extend(d.tolist());ix=np.array(indices[f'{l}:{b}'],dtype=int);values.append(d[ix].sum(axis=1))
   boot=sum(values)/num;paired[scope][feature]={'n':num,'difference':sum(observed)/num,'bootstrap95':[float(x) for x in np.quantile(boot,[.025,.975])],'resamples':2000,'method':'paired blocks within fixed language/book strata; conditional on these nine books'}
 return {'scopes':out,'paired':paired},indices

def placement(target,rows):
 out={}
 for scope in SCOPES:
  out[scope]={}
  for arm in ARMS:
   ref=[r for r in rows if r['id']==arm and r['group_corner'] and (scope=='all' or r['language']==scope)]
   out[scope][arm]=calibrate(target,ref)
 return out

def markdown(z):
 lines=['|Scope|Arm|n|Five floor hits P/X/C/NC/T|J5|C5|Doubles|Conflicts|UNKNOWN|','|---|---|---:|---|---:|---:|---:|---:|---:|']
 for s in SCOPES:
  for a in ARMS:
   q=z['scopes'][s][a];lines.append('|'+ '|'.join(map(str,[s,a,q['n'],'/'.join(str(q['floor_hits'][f]) for f in FLOORS),q['joint'],q['corners'],q['doubles'],q['conflicts'],q['UNKNOWN']]))+'|')
 lines+=['','|Scope|Arm|Feature|All q2.5/median/q97.5|Corner q2.5/median/q97.5|Missing all/corner|INF all/corner|','|---|---|---|---|---|---|---|']
 for s in SCOPES:
  for a in ARMS:
   for f,v in z['scopes'][s][a]['features'].items():
    x,y=v['overall'],v['corners'];lines.append('|'+ '|'.join([s,a,f,'/'.join(str(x[k]) for k in ('q025','median','q975')),'/'.join(str(y[k]) for k in ('q025','median','q975')),str(x['missing'])+'/'+str(y['missing']),str(x['infinite'])+'/'+str(y['infinite'])])+'|')
 lines+=['','|Scope|Contrast|Paired difference|Bootstrap 95%|','|---|---|---:|---|']
 for s in SCOPES:
  for f,q in z['paired'][s].items():lines.append('|'+ '|'.join(map(str,[s,f,q['difference'] if q else None,q['bootstrap95'] if q else None]))+'|')
 return '\n'.join(lines)+'\n'
def write(rows,d):
 d=pathlib.Path(d);d.mkdir(parents=True,exist_ok=True);z,idx=summary(rows);(d/'SUMMARY.json').write_text(json.dumps(z,sort_keys=True,indent=2,allow_nan=False)+'\n');(d/'TABLES.md').write_text(markdown(z));(d/'bootstrap_indices.json').write_text(json.dumps(idx,separators=(',',':'))+'\n');return z
