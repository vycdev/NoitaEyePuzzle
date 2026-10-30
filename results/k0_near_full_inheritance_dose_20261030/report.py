"""Canonical all-dose descriptive consumer; no test-selected threshold/verdict."""
import json,random,collections,numpy as np
from measures import DOSES,FLOORS,FIVE,joint
PAIRS=((90,95),(95,98),(98,100),(90,100));BINARY=tuple(FLOORS)+('J5','J6','C5','C6')
METRICS=('S2','E8','selected_fraction','agreement_nat','agreement_indep','coverage16','coverage24','coverage32')+tuple('bin'+str(i+1) for i in range(5))
def value(r,k):
 if k in FLOORS:return r['hits'][k]
 if k.startswith('coverage'):return r['coverage'][k[8:]]['rate']
 if k.startswith('bin'):return r['bins'][int(k[3:])-1]['rate']
 return r[k]
def status(rows,required=64,control='PASS',runtime='PASS',validation='PASS'):
 idx={(r['trial'],r['dose']):r for r in rows};ids={r['trial'] for r in rows}
 if len(idx)!=len(rows):raise ValueError('duplicate trial/dose')
 if control!='PASS' or validation!='PASS':return 'FAILED_CONTROL'
 if runtime!='PASS':return 'UNPOWERED_RUNTIME'
 if len(ids)!=required or set(idx)!={(i,q) for i in ids for q in DOSES}:return 'MISSING_MAIN'
 return 'COMPLETE_DESCRIPTIVE'
def summary(rr):
 out={'n':len(rr)}
 for k in BINARY:
  v=[value(r,k) for r in rr];out[k]={'pass':sum(x is True for x in v),'fail':sum(x is False for x in v),'unknown':sum(x is None for x in v)}
 for k in METRICS:
  v=[value(r,k) for r in rr];ok=[x for x in v if x is not None];out[k]={'mean':sum(ok)/len(ok) if ok else None,'undefined':len(v)-len(ok)}
 out['occupancy']=[{'count':sum(r['bins'][i]['count'] for r in rr),'opportunities':sum(r['bins'][i]['opportunities'] for r in rr),'rate':sum(r['bins'][i]['count'] for r in rr)/sum(r['bins'][i]['opportunities'] for r in rr) if sum(r['bins'][i]['opportunities'] for r in rr) else None,'undefined':sum(r['bins'][i]['rate'] is None for r in rr)} for i in range(5)]
 out['triangle_conflicts']=[r['trial'] for r in rr if r['graph']['triangle_failures']];out['closure_status']=dict(collections.Counter(r['graph']['closure_status'] for r in rr))
 return out
def margins(r):return {k:r['graph'][k]-v for k,v in FLOORS.items()}|{'triangle_conflicts':r['graph']['triangle_failures'],'closure_status':r['graph']['closure_status']}
def bootstrap(ids,idx):
 rng=random.Random(653100001);strata=collections.defaultdict(list)
 for t in ids:strata[idx[t,90]['language'],t%9].append(t)
 weights=np.zeros((2000,len(ids)),dtype=float);pos={t:i for i,t in enumerate(ids)}
 for row in weights:
  for group in strata.values():
   for _ in group:row[pos[rng.choice(group)]]+=1
 return weights

def tables(rows,required=64,control='PASS',runtime='PASS',validation='PASS',boot=True):
 verdict=status(rows,required,control,runtime,validation);idx={(r['trial'],r['dose']):r for r in rows};ids=sorted({r['trial'] for r in rows});out={'verdict':verdict,'n':len(ids),'expected':required,'doses':DOSES,'curves':{},'contrasts':{},'gaining_J5':{},'reversals':{},'bootstrap':{'draws':2000,'seed':653100001,'unit':'whole block retaining all four doses; within language and modulo-nine book strata; percentile 95%; paired undefined values omitted and counted','descriptive':True}}
 for group in ('all','en','fi'):
  gids=[t for t in ids if group=='all' or next(r for r in rows if r['trial']==t)['language']==group]
  out['curves'][group]={str(q):summary([r for r in rows if r['dose']==q and r['trial'] in gids]) for q in DOSES};out['contrasts'][group]={}
  weights=bootstrap(gids,idx) if boot and gids and all((t,q) in idx for t in gids for q in DOSES) else None
  for lo,hi in PAIRS:
   common=[t for t in gids if (t,lo) in idx and (t,hi) in idx];item={}
   for k in BINARY+METRICS:
    delta=[];known=[];gained=[];lost=[];unknown=[]
    for t in common:
     a,b=value(idx[t,lo],k),value(idx[t,hi],k)
     if a is None or b is None:unknown.append(t);continue
     known.append(t);delta.append(float(b)-float(a))
     if k in BINARY:
      if a is False and b is True:gained.append(t)
      if a is True and b is False:lost.append(t)
    ci=None
    if delta and weights is not None:
     cols=[gids.index(t) for t in known];w=weights[:,cols];den=w.sum(axis=1);num=(w*np.asarray(delta)[None,:]).sum(axis=1);means=num[den>0]/den[den>0];ci=[float(v) for v in np.quantile(means,[.025,.975],method='linear')]
    x={'n':len(known),'unknown_ids':unknown,'mean_change':sum(delta)/len(delta) if delta else None,'ci95':ci}
    if k in BINARY:x.update(gained_ids=gained,lost_ids=lost,stable_pass_ids=[t for t in known if value(idx[t,lo],k) is True and value(idx[t,hi],k) is True],stable_fail_ids=[t for t in known if value(idx[t,lo],k) is False and value(idx[t,hi],k) is False])
    item[k]=x
   out['contrasts'][group][f'{lo}-{hi}']=item
 for lo,hi in PAIRS:
  gains=out['contrasts']['all'][f'{lo}-{hi}']['J5']['gained_ids'];out['gaining_J5'][f'{lo}-{hi}']=[]
  for t in gains:
   a,b=idx[t,lo],idx[t,hi];out['gaining_J5'][f'{lo}-{hi}'].append({'trial':t,'language':a['language'],'book_index':t%9,'all_changing_floor_predicates':{k:[a['hits'][k],b['hits'][k]] for k in FLOORS if a['hits'][k]!=b['hits'][k]},'before_margins':margins(a),'after_margins':margins(b)})
  out['reversals'][f'{lo}-{hi}']={k:out['contrasts']['all'][f'{lo}-{hi}'][k]['lost_ids'] for k in BINARY}
 return out

def markdown(t):
 lines=['# K0 near-full inheritance doses — step 653','',f"**{t['verdict']}**. Synthetic data only; no readable Eye text appeared or was sought, and no Eye inputs were accessed.",'','Fresh main: 64 matched blocks, 32 English/32 Finnish, with four nested doses and one source endpoint pair/key/order per block; 16 excluded pilot blocks. The first 25 tokens are fixed. The donor budget is exactly floor(q × tail length) separately for each body; shuffled consecutive 16-position blocks include the truncated final block. q0 is an endpoint control only.','', 'The five floors are passages ≥18, extras ≥13, known closures ≥69, noncommuting ≥119, triangle support ≥25 with zero conflicts. J6 adds the historical offset floor ≥4. C5/C6 add frozen step-582 onset corners: S2 45–95, first-bin rate ≤6/144 and second-bin rate ≥8/144, using each packet’s actual opportunities. Closures saturate at 70; a capped search is UNKNOWN.','', '| Group | Dose | Passages | Extras | Closures | Noncommuting | Triangle | Offsets | J5 | J6 | C5 | C6 |','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
 for group in ('all','en','fi'):
  for q in DOSES:
   v=t['curves'][group][str(q)];lines.append('| '+group+' | '+str(q)+' | '+' | '.join(str(v[k]['pass']) for k in ('passages','extras','closures','noncommuting','triangle_agreements','max_offsets','J5','J6','C5','C6'))+' |')
 lines+=['','Counts are passes, with all fail/UNKNOWN IDs and undefined numeric values retained in TABLES.json and ROWS.json.','', '| Group | Dose | S2 mean | E8 mean | Selected | NAT agreement | INDEP agreement | Run≥16 | Run≥24 | Run≥32 |','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
 def fmt(x):return 'undefined' if x is None else f'{x:.6f}'
 for group in ('all','en','fi'):
  for q in DOSES:
   v=t['curves'][group][str(q)];lines.append('| '+group+' | '+str(q)+' | '+' | '.join(fmt(v[k]['mean']) for k in METRICS[:8])+' |')
 lines+=['', 'Actual endpoint agreement includes coincident endpoint tokens and differs from selected donor fraction. Literal coverage marks the union of positions in the first body in matching runs in the second, after that pair’s actual shared opening; exposure sums first-body post-opening positions over ordered body pairs, including unequal lengths.','', '| Group | Dose | B1 hits/opps | B2 | B3 | B4 | B5 |','|---|---:|---:|---:|---:|---:|---:|']
 for group in ('all','en','fi'):
  for q in DOSES:
   v=t['curves'][group][str(q)];lines.append('| '+group+' | '+str(q)+' | '+' | '.join(f"{b['count']}/{b['opportunities']}" for b in v['occupancy'])+' |')
 lines+=['', '| Contrast | J5 gained/lost/UNKNOWN | J5 change [95% interval] | C5 gained/lost/UNKNOWN |','|---|---|---|---|']
 for key,v in t['contrasts']['all'].items():
  a,b=v['J5'],v['C5'];lines.append(f"| {key} | {len(a['gained_ids'])}/{len(a['lost_ids'])}/{len(a['unknown_ids'])} | {fmt(a['mean_change'])} {a['ci95']} | {len(b['gained_ids'])}/{len(b['lost_ids'])}/{len(b['unknown_ids'])} |")
 lines+=['','TABLES.json reports every adjacent and 90→100 contrast by language: each floor/J/C transition, exact gained/lost/UNKNOWN IDs, numerical paired changes, and 2,000 whole-block bootstrap intervals stratified by language/book while retaining all doses. These intervals describe this fixed generator and books; they are not a breakpoint fit.','', 'For each J5-gaining group, all changing floor predicates and before→after margins are listed below (margin = support minus threshold; conflicts and closure status are in JSON). Multiple predicates may change.']
 for key,rows in t['gaining_J5'].items():
  lines+=['',f'{key}:']
  if not rows:lines+=['No J5 gains.']
  for r in rows:
   changes=', '.join(f"{k} {r['before_margins'][k]}→{r['after_margins'][k]}" for k in r['all_changing_floor_predicates']);lines.append(f"- {r['trial']} ({r['language']}, book {r['book_index']}): {changes}.")
 lines+=['','Reversal IDs (every floor and J/C, including offset-only losses): '+json.dumps(t['reversals'],sort_keys=True), '', 'Dose changes motifs, edits and sharing arrangement together; it is not a causal copying intervention. Fixed books, manufactured opening structure and a shared canonical discovery/endpoint generator limit generalization. Step 592 is chronology-qualified, 615 failed controls, and 624 added validators after main; none is pooled as clean confirmation. No family verdict, weight, bits, cipher signal or recovery-gate credit follows.','', 'Receipts and commands: [result directory](../results/k0_near_full_inheritance_dose_20261030/REPRODUCE.md). Validation or rebuild disagreement overrides COMPLETE_DESCRIPTIVE.']
 return '\n'.join(lines)+'\n'
def render(rows,**kw):
 t=tables(rows,**kw);return json.dumps(t,indent=2,sort_keys=True,allow_nan=False)+'\n',markdown(t)
