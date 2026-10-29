#!/usr/bin/env python3
"""Task-local order-statistic experiment. Standard library only, one process."""
import collections, fractions, hashlib, json, math, random
from pathlib import Path
F=fractions.Fraction
ROOT=Path(__file__).resolve().parent
COHORTS=['121_TB3','121_TB6','141_TB3','148_Q4','166_TB3','124_O3']
MODES=['stratified_bootstrap','stratified_subset','unstratified_bootstrap']
STRUCT=['passages','extras','max_offsets','closures','noncommuting','triangle_agreements']
FIELDS=['flatness','b','bc','T_b','T_bc','EW_b','S2','E8','early','late','slope','ratio']
REF={'flatness':F(159644,1027),'b':F(8096,73),'bc':F('92.26900584795321'),'T_b':F('7116.508650519031'),'T_bc':F('6863.093117408906'),'EW_b':0.08782557042401293,'S2':F(66),'E8':F('0.227'),'early':F('0.06060606060606061'),'late':F('0.5151515151515151'),'slope':0.010473108393564188,'ratio':F('0.4958886780518659')}
LITERAL={'flatness':F('155.4469328140214'),'b':F('110.9041095890411'),'E8':F(15,66)}
def value(x,field):
 if x is None:return None
 if x=='inf' or x=='Infinity':return math.inf
 return float(x) if field in ('slope','EW_b') else F(x)
def wire(x):
 if x is None:return None
 if x==math.inf:return 'inf'
 if isinstance(x,F):return str(x)
 return x
def load():
 groups={k:[] for k in COHORTS}
 with (ROOT/'generated/rows.jsonl').open() as f:
  for line in f:
   r=json.loads(line);v=r['values'];a={k:value(v[k],k) for k in FIELDS[:8]}
   a.update({k:value(v['marginals'][i],k) for i,k in enumerate(FIELDS[8:])});r['metric']=a;groups[r['cohort']].append(r)
 for k in groups:
  groups[k].sort(key=lambda r:r['trial']);assert len(groups[k])==(128 if k=='148_Q4' else 256)
 return groups
class Compiled:
 def __init__(self,rows):
  self.rows=rows;self.levels={};self.codes={}
  self.onsets=[]
  for r in rows:
   v=r['metric'];corner=v['b'] is not None and v['S2'] is not None and v['b']>=F('110.904') and v['S2']<=66
   triple=corner and F(r['values']['C6'])>=F('32.5091324');self.onsets.append((corner,triple,triple and v['E8'] is not None and v['E8']<=F('.227')))
  for name in FIELDS:
   levels=sorted({r['metric'][name] for r in rows if r['metric'][name] is not None});self.levels[name]=levels;d={v:i for i,v in enumerate(levels)}
   self.codes[name]=[None if r['metric'][name] is None else d[r['metric'][name]] for r in rows]
 def score(self,idx):
  n=len(idx);out={};flags={}
  for name in FIELDS:
   vals=sorted(self.codes[name][i] for i in idx if self.codes[name][i] is not None);m=len(vals);lo=(m+39)//40;hi=(39*m+39)//40
   low=self.levels[name][vals[lo-1]] if m else None;high=self.levels[name][vals[hi-1]] if m else None
   flag=m>0 and low<=REF[name]<=high;flags[name]=flag
   out[name]={'valid':m,'missing':n-m,'infinity':sum(self.levels[name][v]==math.inf for v in vals),'lo_rank':lo,'hi_rank':hi,'low':wire(low),'high':wire(high),'contains':flag}
  hit={k:sum(bool(self.rows[i]['hits'][k]) and not(k=='closures' and self.rows[i]['closure_status']=='UNKNOWN') for i in idx) for k in STRUCT};floor=(n+9)//10;double=sum(self.rows[i]['doubles'] for i in idx)
  sflags={k:hit[k]>=floor for k in STRUCT};v3=all(flags[k] for k in FIELDS[:8]) and all(sflags.values()) and double==0;v5=v3 and all(flags[k] for k in FIELDS[8:])
  literal={k:bool(out[k]['valid'] and value(out[k]['low'],k)<=ref<=value(out[k]['high'],k)) for k,ref in LITERAL.items()}
  literal_v3=all(flags[k] for k in FIELDS[2:8]) and literal['flatness'] and literal['b'] and all(sflags.values()) and double==0
  historical_v3=all(flags[k] for k in FIELDS[:7]) and literal['E8'] and all(sflags.values()) and double==0
  onset=[self.onsets[i] for i in idx]
  return {'literal_v3':literal_v3,'literal_v5':literal_v3 and all(flags[k] for k in FIELDS[8:]),'historical_v3':historical_v3,'historical_v5':historical_v3 and all(flags[k] for k in FIELDS[8:]),'endpoints':out,'structure_counts':hit,'structure_floor':floor,'structure_flags':sflags,'doubles':double,'v3':v3,'v5':v5,'literal':literal,'onset_counts':[sum(x[j] for x in onset) for j in range(3)]}
def selections(rows,mode,cohort,n):
 seedname='121_pair' if cohort in ('121_TB3','121_TB6') else cohort
 seed=int.from_bytes(hashlib.sha256(f'231000000|{mode}|{seedname}'.encode()).digest()[:16],'big');rng=random.Random(seed)
 en=[i for i,r in enumerate(rows) if r['language']=='en'];fi=[i for i,r in enumerate(rows) if r['language']=='fi'];whole=list(range(len(rows)))
 for _ in range(n):
  if mode=='stratified_bootstrap':yield [rng.choice(en) for _ in range(64)]+[rng.choice(fi) for _ in range(64)]
  elif mode=='stratified_subset':yield rng.sample(en,64)+rng.sample(fi,64)
  elif mode=='unstratified_bootstrap':yield [rng.choice(whole) for _ in range(128)]
  else:raise ValueError(mode)
def count_oracle(rows,idx):
 # Inclusive containment by counts; no endpoint sorting and independent of Compiled.
 n=len(idx);flags={};den={}
 for k in FIELDS:
  values=[rows[i]['metric'][k] for i in idx if rows[i]['metric'][k] is not None];m=len(values);lo=(m+39)//40;hi=(39*m+39)//40;t=REF[k]
  flags[k]=bool(m and sum(x<=t for x in values)>=lo and sum(x<t for x in values)<hi);den[k]=m
 hit={k:sum(bool(rows[i]['hits'][k]) and not(k=='closures' and rows[i]['closure_status']=='UNKNOWN') for i in idx) for k in STRUCT}
 floor=(n+9)//10;doubles=sum(rows[i]['doubles'] for i in idx);v3=all(flags[k] for k in FIELDS[:8]) and all(v>=floor for v in hit.values()) and doubles==0;v5=v3 and all(flags[k] for k in FIELDS[8:])
 return {'flags':flags,'valid':den,'hits':hit,'doubles':doubles,'v3':v3,'v5':v5}
def sorted_oracle(rows,idx):
 out={}
 for k in FIELDS:
  vals=sorted(rows[i]['metric'][k] for i in idx if rows[i]['metric'][k] is not None);n=len(vals)
  out[k]=(wire(vals[(n+39)//40-1]),wire(vals[(39*n+39)//40-1])) if n else (None,None)
 return out
