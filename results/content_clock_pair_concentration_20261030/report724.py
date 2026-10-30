"""Allocation summaries and deterministic stratified paired bootstrap."""
import collections,json,math,random
ROLES=['K0','UP_SUM2','DOWN_SUM2','K0_NULL','UP_SUM2_NULL','DOWN_SUM2_NULL']
FIELDS=['isolated8','isolated13','n4','n8','n13','maximum','rest','full_maximum','S2','runs8','runs13']
def histogram(xs):return dict(sorted(collections.Counter(str(x) for x in xs).items(),key=lambda p:int(p[0])))
def summaries(rows):
 out={}
 scopes=['all','en','fi']+['book:'+str(b) for b in sorted({r['book'] for r in rows})]
 for scope in scopes:
  out[scope]={}
  for role in ROLES:
   a=[r for r in rows if r['role']==role and (scope=='all' or r['language']==scope or scope=='book:'+str(r['book']))]
   long=[r for r in a if r['n13']];long8=[r for r in a if r['n8']];n=len(a)
   z={'n':n,'long13_n':len(long),'long8_n':len(long8),'isolated8_given_long8':sum(r['isolated8'] for r in long8),'run8_events':sum(r['runs8'] for r in a),'run13_events':sum(r['runs13'] for r in a),'pair8_events':sum(r['n8'] for r in a),'pair13_events':sum(r['n13'] for r in a),'dominant_pair_ties':dict(collections.Counter(str(p) for r in a for p in r['dominant_ties'])),'undefined_share':sum(r['top2'] is None for r in a),'isolated8':sum(r['isolated8'] for r in a),'isolated13':sum(r['isolated13'] for r in a),'isolated8_given_long13':sum(r['isolated8'] for r in long),'isolated13_given_long13':sum(r['isolated13'] for r in long),'distributions':{f:histogram([r[f] for r in a]) for f in FIELDS if f not in ('isolated8','isolated13')},'compare29_66':histogram([r['compare29_66'] for r in a if r['compare29_66'] is not None]),'top_pair_ties':histogram([len(r['top_pair_ties']) for r in a]),'top_pair_identity':dict(collections.Counter(str(p) for r in a for p in r['top_pair_ties'])),'shares':dict(collections.Counter(str(r['top2']) for r in a)),'fixed_shares':dict(collections.Counter(str(r['fixed2']) for r in a)),'zero_event_upper95':1-.025**(1/n) if n else None}
   out[scope][role]=z
 return out

def contrasts(rows):
 data={(r['trial'],r['role']):r for r in rows}; ids=sorted({r['trial'] for r in rows}); out={}
 for a,b in [('UP_SUM2','K0'),('DOWN_SUM2','K0'),('K0','K0_NULL'),('UP_SUM2','UP_SUM2_NULL'),('DOWN_SUM2','DOWN_SUM2_NULL')]:
  pairs=[(data[(t,a)],data[(t,b)]) for t in ids if (t,a) in data and (t,b) in data]; n=len(pairs)
  out[a+'-'+b]={'n':n, 'individual_isolated8':[sum(x['isolated8'] for x,y in pairs),sum(y['isolated8'] for x,y in pairs)],'individual_isolated13':[sum(x['isolated13'] for x,y in pairs),sum(y['isolated13'] for x,y in pairs)],'difference8':sum(x['isolated8']-y['isolated8'] for x,y in pairs)/n if n else None,'difference13':sum(x['isolated13']-y['isolated13'] for x,y in pairs)/n if n else None}
 return out

def bootstrap(rows,draws=2000,seed=72420261030):
 groups={}
 for r in rows:
  g=groups.setdefault(r['trial'],{'stratum':(r['language'],r['book']),'roles':{}});assert g['stratum']==(r['language'],r['book']);g['roles'][r['role']]=r
 strata=collections.defaultdict(list)
 for g in groups.values():strata[g['stratum']].append(g['roles'])
 rng=random.Random(seed);vals=collections.defaultdict(list)
 for _ in range(draws):
  sampled=[s[rng.randrange(len(s))] for k,s in sorted(strata.items()) for __ in range(len(s))]
  for a,b in [('UP_SUM2','K0'),('DOWN_SUM2','K0'),('K0','K0_NULL'),('UP_SUM2','UP_SUM2_NULL'),('DOWN_SUM2','DOWN_SUM2_NULL')]:
   paired=[(g[a],g[b]) for g in sampled if a in g and b in g]
   for f in ('isolated8','isolated13'):
    if paired:vals[a+'-'+b+':'+f].append(sum(x[f]-y[f] for x,y in paired)/len(paired))
  for a in ROLES:
   arm=[g[a] for g in sampled if a in g];long=[r for r in arm if r['n13']];long8=[r for r in arm if r['n8']]
   for f in ('isolated8','isolated13'):
    if arm:vals[a+':'+f].append(sum(r[f] for r in arm)/len(arm))
    if long:vals[a+':'+f+'_given13'].append(sum(r[f] for r in long)/len(long))
    if long8:vals[a+':'+f+'_given8'].append(sum(r[f] for r in long8)/len(long8))
 result={}
 for k in [a+':'+f+s for a in ROLES for f in ('isolated8','isolated13') for s in ('','_given13','_given8')]+[a+'-'+b+':'+f for a,b in [('UP_SUM2','K0'),('DOWN_SUM2','K0'),('K0','K0_NULL'),('UP_SUM2','UP_SUM2_NULL'),('DOWN_SUM2','DOWN_SUM2_NULL')] for f in ('isolated8','isolated13')]:
  v=sorted(vals[k]);result[k]={'defined':len(v),'undefined':draws-len(v),'percentiles':[v[max(0,math.ceil(.025*len(v))-1)],v[max(0,math.ceil(.975*len(v))-1)]] if v else None}
 return {'draws':draws,'seed':seed,'intervals':result}

def markdown(summary,contrast):
 l=['|Role|n|isolated ≥8|isolated ≥13|any ≥13|','|---|---:|---:|---:|---:|']
 for a,z in summary['all'].items():l.append(f"|{a}|{z['n']}|{z['isolated8']}|{z['isolated13']}|{z['long13_n']}|")
 l.extend(['','|Contrast|n|isolated ≥8 difference|isolated ≥13 difference|','|---|---:|---:|---:|'])
 for k,z in contrast.items():l.append(f"|{k}|{z['n']}|{z['difference8']}|{z['difference13']}|")
 return '\n'.join(l)+'\n'
