"""Separate vector-indexed report consumer, rebuilding all published tables from rows."""
import collections,datetime,json,pathlib,statistics,time
import numpy as np
D=pathlib.Path(__file__).resolve().parent;rows=[json.loads(x) for x in (D/'generated/main_rows.jsonl').read_text().splitlines()];started=time.monotonic()
arms=['K0']+['R_6_'+str(i) for i in range(1,6)];floors={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25};bins=['1_4','5_8','9_16','17_32','33_64'];book=lambda r:str(r['book']['id']) if isinstance(r['book'],dict) else str(r['book'])
by={(r['trial'],r['id']):r for r in rows};ids=sorted({r['trial'] for r in rows});assert len(by)==len(rows)==len(ids)*6
summ={}
for arm in arms:
 summ[arm]={}
 for lang in ('all','en','fi'):
  q=[r for r in rows if r['id']==arm and (lang=='all' or r['language']==lang)]
  if not q:summ[arm][lang]={'status':'MISSING'};continue
  def median(key):
   v=[r[key] for r in q if r[key] is not None];return statistics.median(v) if v else None
  counts=np.array([r['lag_counts'][:16] for r in q],dtype='int64').sum(axis=0).tolist();opps=np.array([r['opportunities'][:16] for r in q],dtype='int64').sum(axis=0).tolist()
  summ[arm][lang]=dict(status='OK',n=len(q),floor_hits={k:sum(r['hits'][k] for r in q) for k in floors},floor_median={k:median(k) for k in floors},J=sum(r['joint'] for r in q),C=sum(r['corner'] for r in q),S2=median('S2'),E8=median('E8'),E8_undefined=sum(r['E8'] is None for r in q),occupancy={k:median('occupancy_'+k) for k in bins},pooled_lag_1_16=[n/d if d else None for n,d in zip(counts,opps)],lag_counts_1_16=counts,opportunities_1_16=opps,doubles=sum(r['doubles'] for r in q),closure_unknown=sum(r['closure_status']=='UNKNOWN' for r in q),offset_ge4_report_only=sum(r['max_offsets']>=4 for r in q),books=dict(collections.Counter(book(r) for r in q)))
strata=collections.defaultdict(list)
for t in ids:strata[(by[t,'K0']['language'],book(by[t,'K0']))].append(t)
def draws(seed):
 rng=np.random.default_rng(seed);trial_draw=np.concatenate([rng.choice(strata[k],(10000,len(strata[k]))) for k in sorted(strata)],axis=1);return np.searchsorted(np.array(ids),trial_draw)
pairidx=draws(654900000);riseidx=draws(654900001);pairs=[('R_6_'+str(i+1),'R_6_'+str(i)) for i in range(1,5)]+[('R_6_'+str(i),'R_6_3') for i in (1,2,4,5)];contrasts={};rise={}
for a,b in pairs:
 name=a+' minus '+b;contrasts[name]={}
 for field in ['S2','E8','joint','corner']+['occupancy_'+x for x in bins]:
  diff=np.array([float(by[t,a][field])-float(by[t,b][field]) if by[t,a][field] is not None and by[t,b][field] is not None else np.nan for t in ids]);
  if np.isnan(diff).any():contrasts[name][field]={'status':'UNDEFINED','missing':int(np.isnan(diff).sum())}
  else:contrasts[name][field]={'status':'OK','mean':float(np.mean(diff)),'interval95':list(map(float,np.quantile(np.mean(diff[pairidx],axis=1),[.025,.975])))}
 def r(t,arm):return by[t,arm]['occupancy_5_8']-by[t,arm]['occupancy_1_4']
 diff=np.array([r(t,a)-r(t,b) for t in ids]);rise[name]={'mean':float(np.mean(diff)),'interval95':list(map(float,np.quantile(np.mean(diff[riseidx],axis=1),[.025,.975])))}
contrast={'seed':654900000,'replicates':10000,'strata':{str(k):len(v) for k,v in strata.items()},'contrasts':contrasts};margin={}
for a in arms:
 margin[a]={k:[r['trial'] for r in rows if r['id']==a and abs(r[k]-v)<=1] for k,v in floors.items()};margin[a]['S2_44_45_95_96']=[r['trial'] for r in rows if r['id']==a and r['S2'] in [44,45,95,96]]
revs={}
for field in ['S2']+['occupancy_'+b for b in bins]:
 revs[field]={}
 for j in (2,3,4):
  revs[field][str(j)]=[]
  for t in ids:
   v=[by[t,'R_6_'+str(x)][field] for x in (j-1,j,j+1)]
   if None not in v and (v[1]-v[0])*(v[2]-v[1])<0:revs[field][str(j)].append(t)
details={'definition':'Margin IDs are within one count of each floor or on either side of S2 band. Reversal IDs have opposite strict signs in consecutive within-block delay changes. Late-minus-early means occupancy_5_8 minus occupancy_1_4.','floor_margin_ids':margin,'local_reversal_ids':revs,'late_minus_early_changes':rise,'bootstrap_seed':654900001,'bootstrap_replicates':10000}
header='|Arm/language|n|P/X/C/NC/T hits|J|C|median S2|median E8|occupancy bins 1–4/5–8/9–16/17–32/33–64|\n|---|---:|---|---:|---:|---:|---:|---|\n';lines=[]
for a in arms:
 for lang in ('all','en','fi'):
  x=summ[a][lang]
  if x['status']!='OK':lines.append(f'|{a}/{lang}|—|MISSING|—|—|—|—|—|');continue
  fields='/'.join(str(x['floor_hits'][k]) for k in floors);e='NA' if x['E8'] is None else format(x['E8'],'.4f');occ='/'.join('NA' if x['occupancy'][b] is None else format(x['occupancy'][b],'.4f') for b in bins);lines.append(f"|{a}/{lang}|{x['n']}|{fields}|{x['J']}|{x['C']}|{x['S2']}|{e}|{occ}|")
md=header+'\n'.join(lines)+'\n';results={'summary':summ==json.loads((D/'SUMMARY.json').read_text()),'contrasts':contrast==json.loads((D/'CONTRASTS.json').read_text()),'details':details==json.loads((D/'DETAILS.json').read_text()),'markdown':md==(D/'TABLE.md').read_text()};out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS' if all(results.values()) else 'DISAGREES','comparisons':results,'elapsed_seconds':time.monotonic()-started};(D/'CONSUMER2_CHECKPOINT.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
