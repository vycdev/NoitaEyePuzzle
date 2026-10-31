from common754 import *
from reduce754 import tables,renderer,finalizer
from rectangle754 import decompose
import numpy as np

def cards():
 rows=[augment(r) for r in readrows(G/'rectangle_rows.jsonl')];bulk=json.loads((G/'rectangle_bootstrap.json').read_text());out={};rng=np.random.default_rng(754090400)
 fields=['total','S2','E8','R','J','M','mean_class','classes_above5','b','Omega','joint','C5','C5B15','TRIPLE','E','runs13']+['bin'+str(i) for i in range(5)]+['floor_'+f for f in FLOORS]
 for lang in ['en','fi','all']:
  langs=['en','fi'] if lang=='all' else [lang];v=[r for r in rows if r['language'] in langs];entry={'n_cells':len(v),'distinct_keys':64*len(langs),'distinct_sources':8*len(langs),'language':lang,'C5':{'count':sum(r['C5'] for r in v),'rate':statistics.mean(r['C5'] for r in v),'interval_type':'crossed whole-key/source bootstrap; no binomial independence claim'},'metrics':{}}
  for f in fields:
   matrices=[];point=[];draws=[]
   for l in langs:
    by={(r['source_index'],r['key_index']):r for r in rows if r['language']==l}
    def get(r):
     if f.startswith('floor_'):return float(r['hits'][f[6:]])
     if f.startswith('bin'):a,b=[(0,4),(4,8),(8,16),(16,32),(32,64)][int(f[3:])];return sum(r['lag_counts'][a:b])
     return float(r[f]) if r.get(f) is not None else np.nan
    a=np.array([[get(by[i,j]) for j in range(64)] for i in range(8)]);ix=bulk['indices'][l];d=a[np.array(ix['source'])[:,:,None],np.array(ix['key'])[:,None,:]].reshape(2000,512);draws.append(d);point.extend(a.ravel())
   arr=np.concatenate(draws,axis=1);israte=f in ['joint','C5','C5B15','TRIPLE','E','runs13'] or f.startswith('floor_');fn=np.nanmean if f=='total' or israte else np.nanmedian;bs=fn(arr,axis=1);entry['metrics'][f]={'estimate':float(fn(point)),'interval95':np.quantile(bs,[.025,.975]).tolist(),'statistic':'mean' if f=='total' or israte else 'median'}
   if f=='C5':entry['C5']['interval95']=entry['metrics'][f]['interval95']
  out[lang]=entry
 pooled={}
 for c in ['source','key','interaction']:
  pooled[c]=sum(json.loads((D/'RECTANGLE.json').read_text())['languages'][l]['E8']['corrected'][c] for l in ['en','fi'])/sum(json.loads((D/'RECTANGLE.json').read_text())['languages'][l]['E8']['total'] for l in ['en','fi'])
 sensitivity={}
 for l in ['en','fi']:
  by={(r['source_index'],r['key_index']):r for r in rows if r['language']==l};a=np.array([[by[i,j]['E8'] for j in range(64)] for i in range(8)]);ks=[];ss=[]
  for b in range(2000):ks.append(decompose(a[:,rng.integers(0,64,64)])['corrected_key_SD']);ss.append(decompose(a[rng.integers(0,8,8),:])['corrected_key_SD'])
  sensitivity[l]={'whole_key_only_SD95':np.quantile(ks,[.025,.975]).tolist(),'whole_source_only_SD95':np.quantile(ss,[.025,.975]).tolist()}
 save('RECTANGLE_CARD.json',{'role':'LATE_DESCRIPTIVE','groups':out,'pooled_corrected_E8_shares':pooled,'single_axis_bootstrap_sensitivity':sensitivity,'warning':'Crossed resampling of only8 source rows duplicates their interaction patterns; near-zero corrected key component has upward-shifted percentile intervals. These intervals do not prove a nonzero key effect.'})
 saved=readrows(OLD/'generated/main/rows.jsonl');direct={}
 for arm in ['K0','K0_LOW']:
  for l in ['all','en','fi']:
   v=[r for r in saved if r['id']==arm and (l=='all' or r['language']==l)];direct[arm+'/'+l]=event([45<=r['S2']<=95 and r['E8'] is not None and r['E8']<=.227 for r in v])
 save('SAVED_DIRECT_JOINT.json',{'role':'LATE_DESCRIPTIVE','source':'sealed751 independent main blocks; no new draws','rule':'inclusive45<=S2<=95 and E8<=.227','events':direct,'K0_LATE':'NOT_RUN; saved K0_LOW is not a late-selected arm'})
 return out
if __name__=='__main__':cards()
