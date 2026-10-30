#!/Users/vycdev/eyeloop/venv/bin/python
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import json,pathlib,sys,math,collections
import numpy as np
D=pathlib.Path(__file__).resolve().parent

def consume(path,out,rep=2000):
 rows=[json.loads(l) for l in open(path)]; blocks={}
 for r in rows:
  key=(r['trial'],r['arm']);
  if key in blocks:raise ValueError('duplicate')
  blocks[key]=r
 ids=sorted({r['trial'] for r in rows}); assert set(blocks)=={(t,a) for t in ids for a in ('R_6_3','K0')}
 pairs=[[blocks[t,a] for a in ('R_6_3','K0')] for t in ids];n=len(pairs)
 lang=np.array([p[0]['language'] for p in pairs]);book=np.array([str(p[0]['book']) for p in pairs]);corner=np.array([[x['corner'] for x in p] for p in pairs],bool)
 # Feature vectors contain additive b, total self, total cross, nine selves, nine symmetric allocations, sorted contribution cumulative shares.
 V=[]
 for p in pairs:
  pair=[]
  for r in p:
   b=r['b'];s=np.array(r['self']);cross=sum(r['cross'][i][j] for i in range(9) for j in range(i+1,9)); lab=np.sort(r['label'])[::-1];shares=np.cumsum(lab)/b if b else np.full(83,np.nan)
   assert abs(b-s.sum()-cross)<1e-7 and abs(b-sum(r['alloc']))<1e-7
   pair.append(np.r_[b,s.sum(),cross,s,r['alloc'],shares,[r['cross'][i][j] for i in range(9) for j in range(i+1,9)],lab])
  V.append(pair)
 V=np.array(V); names=['b','self_total','cross_total']+[f'self_{i+1}' for i in range(9)]+[f'alloc_{i+1}' for i in range(9)]+[f'cumulative_top_{i}' for i in range(1,84)]+[f'cross_{i+1}_{j+1}' for i in range(9) for j in range(i+1,9)]+[f'ordered_label_{i}' for i in range(1,84)]
 scopes=('all','en','fi'); strata=('all_pair','own_corner','both_corner','r_only','k_only','neither')
 def mask(ix,scope,stratum,arm):
  c=corner[ix];m=np.ones(len(ix),bool) if scope=='all' else lang[ix]==scope
  if stratum=='own_corner':m &= c[:,arm]
  if stratum=='both_corner':m &= c[:,0]&c[:,1]
  if stratum=='r_only':m &= c[:,0]&~c[:,1]
  if stratum=='k_only':m &= ~c[:,0]&c[:,1]
  if stratum=='neither':m &= ~c[:,0]&~c[:,1]
  return m
 def stats(ix):
  res={}
  for scope in scopes:
   for st in strata:
    a,b=(mask(ix,scope,st,j) for j in (0,1)); key=scope+'/'+st;res[key]={}
    for j,m in enumerate((a,b)):
     arr=V[ix[m],j,:]; counts=np.sum(np.isfinite(arr),axis=0); sums=np.nansum(arr,axis=0);means=np.divide(sums,counts,out=np.full(len(names),np.nan),where=counts>0)
     res[key][('R','K')[j]]={'n':int(m.sum()),'mean':means}
    res[key]['delta']=res[key]['K']['mean']-res[key]['R']['mean']
  return res
 full=stats(np.arange(n));rng=np.random.default_rng(66520261030); strata_idx=[np.flatnonzero((lang==l)&(book==b)) for l,b in sorted(set(zip(lang,book)))];dist={key:[] for key in full}
 for _ in range(rep):
  ix=np.concatenate([rng.choice(a,size=len(a),replace=True) for a in strata_idx]);s=stats(ix)
  for key in dist:dist[key].append(s[key]['delta'])
 def clean(x):
  if isinstance(x,np.ndarray):return [clean(v) for v in x]
  if isinstance(x,(np.floating,float)):return float(x) if np.isfinite(x) else None
  if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
  return x
 summary={}
 for key,entry in full.items():
  arr=np.asarray(dist[key]); valid=np.isfinite(arr);interval=[]
  for j in range(len(names)):
   vals=arr[valid[:,j],j];interval.append([float(np.quantile(vals,.025)),float(np.quantile(vals,.975))] if len(vals) else [None,None])
  summary[key]={'R':clean(entry['R']),'K':clean(entry['K']),'delta':clean(entry['delta']),'delta_interval':interval,'valid_resamples':valid.sum(axis=0).tolist()}
 # Nearest-rank witness groups for each marginal, tie-broken by trial.
 witnesses={}; distributions={}
 for scope in scopes:
  for st in strata:
   key=scope+'/'+st; witnesses[key]={};distributions[key]={}
   for j,arm in enumerate(('R','K')):
    idx=np.flatnonzero(mask(np.arange(n),scope,st,j)); ordered=sorted(idx,key=lambda i:(V[i,j,0],ids[i]));vals=[float(V[i,j,0]) for i in ordered]
    if vals:
     q=lambda p:vals[max(0,math.ceil(p*len(vals))-1)]
     wi=ordered[math.ceil(.5*len(vals))-1];witnesses[key][arm]=pairs[wi][j];distributions[key][arm]={'n':len(vals),'q025':q(.025),'median':q(.5),'q975':q(.975),'min':vals[0],'max':vals[-1]}
    else:witnesses[key][arm]=None;distributions[key][arm]={'n':0}
 out=pathlib.Path(out);out.mkdir(parents=True,exist_ok=True)
 data={'feature_names':names,'summary':summary,'distributions':distributions,'median_witnesses':witnesses,'seed':66520261030,'resamples':rep,'resampling':'whole paired blocks within actual language and book; corner membership recomputed on each resample','undefined':'null, with finite resample counts'}
 (out/'SUMMARY.json').write_text(json.dumps(data,sort_keys=True,indent=2,allow_nan=False)+'\n')
 f=lambda x: 'undefined' if x is None else f'{x:.6f}'
 lines=['|Scope/stratum|R n|K n|R median|K median|K−R mean|self difference|cross difference|95% interval on mean difference|','|---|---:|---:|---:|---:|---:|---:|---:|---|']
 for key,e in summary.items():
  di=distributions[key];ci=e['delta_interval'][0];lines.append('|'+ '|'.join([key,str(e['R']['n']),str(e['K']['n']),f(di['R'].get('median')),f(di['K'].get('median')),f(e['delta'][0]),f(e['delta'][1]),f(e['delta'][2]),f(ci[0])+' to '+f(ci[1])])+'|')
 lines+=['','|Scope/stratum|Arm|Mean body self (1–9)|Mean symmetric allocation (1–9)|Mean cumulative share top 1/5/10/20 of 83 labels|','|---|---|---|---|---|']
 for key,e in summary.items():
  for arm in ('R','K'):
   m=e[arm]['mean'];lines.append('|'+ '|'.join([key,arm,', '.join(f(x) for x in m[3:12]),', '.join(f(x) for x in m[12:21]),'/'.join(f(m[21+i-1]) for i in (1,5,10,20))])+'|')
 (out/'TABLES.md').write_text('\n'.join(lines)+'\n')
 extra=['|Scope/stratum|Arm|Mean signed cross-body pair terms, ordered (1,2) through (8,9)|Mean sorted label contributions, ranks 1–83|','|---|---|---|---|']
 for key,e in summary.items():
  for arm in ('R','K'):
   m=e[arm]['mean'];extra.append('|'+ '|'.join([key,arm,', '.join(f(x) for x in m[104:140]),', '.join(f(x) for x in m[140:223])])+'|')
 (out/'DETAILS.md').write_text('\n'.join(extra)+'\n')
 return data
if __name__=='__main__':consume(sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 2000)
