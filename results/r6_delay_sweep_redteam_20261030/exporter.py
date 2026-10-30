"""Independent whole-block summarization and fixed stratified paired bootstrap."""
from collections import Counter,defaultdict
from statistics import median
import numpy as np
from independent import FLOORS,NAMES
ARMS=['K0']+[f'R_6_{n}' for n in range(1,6)]
PAIRS=[(f'R_6_{i+1}',f'R_6_{i}') for i in range(1,5)]+[(f'R_6_{i}','R_6_3') for i in (1,2,4,5)]
def bkid(r):return str(r['book']['id']) if isinstance(r['book'],dict) else str(r['book'])
def med(xs):
 xs=[x for x in xs if x is not None];return median(xs) if xs else None
def validate(rows):
 ids={}
 for r in rows:
  key=(r['trial'],r['id'])
  if key in ids:raise ValueError('duplicate row')
  ids[key]=r
 ts=sorted({t for t,a in ids})
 if not ts or any((t,a) not in ids for t in ts for a in ARMS) or len(ids)!=len(ts)*6:raise ValueError('missing or unexpected row')
 for t in ts:
  for a in ARMS:
   if (ids[t,a]['language'],bkid(ids[t,a]))!=(ids[t,'K0']['language'],bkid(ids[t,'K0'])):raise ValueError('stratum mismatch')
 return ids,ts
def summary(rows):
 validate(rows);result={}
 for a in ARMS:
  result[a]={}
  for lang in ('all','en','fi'):
   subset=[r for r in rows if r['id']==a and (lang=='all' or r['language']==lang)]
   if not subset:result[a][lang]={'status':'MISSING'};continue
   hits=[sum(r['lag_counts'][i] for r in subset) for i in range(16)];op=[sum(r['opportunities'][i] for r in subset) for i in range(16)]
   result[a][lang]={'status':'OK','n':len(subset),'floor_hits':{f:sum(r['hits'][f] for r in subset) for f in FLOORS},'floor_median':{f:med([r[f] for r in subset]) for f in FLOORS},'J':sum(r['joint'] for r in subset),'C':sum(r['corner'] for r in subset),'S2':med([r['S2'] for r in subset]),'E8':med([r['E8'] for r in subset]),'E8_undefined':sum(r['E8'] is None for r in subset),'occupancy':{n:med([r['occupancy_'+n] for r in subset]) for n in NAMES},'pooled_lag_1_16':[h/o if o else None for h,o in zip(hits,op)],'lag_counts_1_16':hits,'opportunities_1_16':op,'doubles':sum(r['doubles'] for r in subset),'closure_unknown':sum(r['closure_status']=='UNKNOWN' for r in subset),'offset_ge4_report_only':sum(r['max_offsets']>=4 for r in subset),'books':dict(Counter(bkid(r) for r in subset))}
 return result
def indexes(rows,seed,rep):
 by,ts=validate(rows);groups=defaultdict(list)
 for t in ts:groups[by[t,'K0']['language'],bkid(by[t,'K0'])].append(t)
 rng=np.random.default_rng(seed);ind=np.concatenate([rng.choice(v,(rep,len(v))) for _,v in sorted(groups.items())],axis=1)
 return by,ts,groups,ind
def paired(rows,rep=10000):
 by,ts,groups,ind=indexes(rows,654900000,rep);res={}
 for a,b in PAIRS:
  data={}
  for field in ['S2','E8','joint','corner']+['occupancy_'+n for n in NAMES]:
   dif={t:float(by[t,a][field])-float(by[t,b][field]) if by[t,a][field] is not None and by[t,b][field] is not None else np.nan for t in ts};v=np.array([dif[t] for t in ts]);
   if np.isnan(v).any():data[field]={'status':'UNDEFINED','missing':int(np.isnan(v).sum())};continue
   boot=v[np.searchsorted(np.array(ts),ind)].mean(axis=1);data[field]={'status':'OK','mean':float(v.mean()),'interval95':[float(q) for q in np.quantile(boot,[.025,.975])]}
  res[a+' minus '+b]=data
 return {'seed':654900000,'replicates':rep,'strata':{str(k):len(v) for k,v in groups.items()},'contrasts':res}
def supplemental(rows,rep=10000):
 by,ts,groups,ind=indexes(rows,654900001,rep);marg={};rev={}
 for a in ARMS:
  marg[a]={f:[r['trial'] for r in rows if r['id']==a and abs(r[f]-v)<=1] for f,v in FLOORS.items()};marg[a]['S2_44_45_95_96']=[r['trial'] for r in rows if r['id']==a and r['S2'] in (44,45,95,96)]
 for f in ['S2']+['occupancy_'+n for n in NAMES]:
  rev[f]={}
  for d in (2,3,4):
   rev[f][str(d)]=[t for t in ts if all(by[t,f'R_6_{j}'][f] is not None for j in (d-1,d,d+1)) and (by[t,f'R_6_{d}'][f]-by[t,f'R_6_{d-1}'][f])*(by[t,f'R_6_{d+1}'][f]-by[t,f'R_6_{d}'][f])<0]
 def rise(r):return r['occupancy_5_8']-r['occupancy_1_4'] if r['occupancy_5_8'] is not None and r['occupancy_1_4'] is not None else None
 changes={}
 for a,b in PAIRS:
  dif={t:(rise(by[t,a])-rise(by[t,b])) if rise(by[t,a]) is not None and rise(by[t,b]) is not None else np.nan for t in ts};arr=np.array([dif[t] for t in ts])
  if np.isnan(arr).any():changes[a+' minus '+b]={'status':'UNDEFINED','missing':int(np.isnan(arr).sum())};continue
  boot=arr[np.searchsorted(np.array(ts),ind)].mean(axis=1);changes[a+' minus '+b]={'mean':float(arr.mean()),'interval95':[float(x) for x in np.quantile(boot,[.025,.975])]}
 return {'definition':'Margin IDs are within one count of each floor or on either side of S2 band. Reversal IDs have opposite strict signs in consecutive within-block delay changes. Late-minus-early means occupancy_5_8 minus occupancy_1_4.','floor_margin_ids':marg,'local_reversal_ids':rev,'late_minus_early_changes':changes,'bootstrap_seed':654900001,'bootstrap_replicates':rep}
def markdown(s):
 out=['|Arm/language|n|P/X/C/NC/T hits|J|C|median S2|median E8|occupancy bins 1–4/5–8/9–16/17–32/33–64|','|---|---:|---|---:|---:|---:|---:|---|']
 for a in ARMS:
  for l in ('all','en','fi'):
   r=s[a][l]
   if r['status']!='OK':out.append(f'|{a}/{l}|—|MISSING|—|—|—|—|—|');continue
   hits='/'.join(str(r['floor_hits'][f]) for f in FLOORS);occ='/'.join('NA' if r['occupancy'][n] is None else f"{r['occupancy'][n]:.4f}" for n in NAMES);e='NA' if r['E8'] is None else f"{r['E8']:.4f}"
   out.append(f"|{a}/{l}|{r['n']}|{hits}|{r['J']}|{r['C']}|{r['S2']}|{e}|{occ}|")
 return '\n'.join(out)+'\n'
def status(state,rows):
 if state!='OK':return {'status':state,'summary':None},f'|Status|{state}|\n'
 s=summary(rows);return {'status':'OK','summary':s},markdown(s)
