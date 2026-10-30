"""Whole-block allocation tables and fixed-stratum paired resampling."""
import collections,random,json,math
from instrument700 import paired
ROLES=('DP24','DP24_NULL','K0','DICE24')
COMPARISONS=(('DP24','K0'),('DP24','DP24_NULL'),('DICE24','DP24'))
def statistics(rows):
 out={}
 for a,b in COMPARISONS:
  data=[(r.get(a),r.get(b)) for r in rows]; value=paired(data); n=len(rows)
  # Binary completions retain the allocated denominator and all known outcomes.
  if n:
   low=sum((x if x is not None else 0)-(y if y is not None else 1) for x,y in data)/n
   high=sum((x if x is not None else 1)-(y if y is not None else 0) for x,y in data)/n
  else:low=high=None
  best=[];worst=[]
  for x,y in data:
   choices=[(i,j) for i in ((0,1) if x is None else (x,)) for j in ((0,1) if y is None else (y,))]
   best.append(max(choices,key=lambda z:z[0]-z[1]));worst.append(min(choices,key=lambda z:z[0]-z[1]))
  value.update(allocated=n,bounds=[low,high],p_completion=[paired(best)['p'],paired(worst)['p']],discordant_blocks=[r['block'] for r in rows if r.get(a) is not None and r.get(b) is not None and r[a]!=r[b]])
  out[a+'-'+b]=value
 return out

def table(rows):
 standardized={}
 for a,b in COMPARISONS:
  ds=[paired((r.get(a),r.get(b)) for r in rows if r['language']==lang)['difference'] for lang in ('en','fi')]
  standardized[a+'-'+b]=sum(ds)/2 if all(x is not None for x in ds) else None
 return {'standardized_50_50':standardized,'allocation':len(rows),'weights':{'languages':dict(collections.Counter(r['language'] for r in rows)),'books':dict(sorted(collections.Counter(str(r['book']) for r in rows).items()))},'roles':{role:{'complete':sum(r.get(role) is not None for r in rows),'failed':sum(r.get(role) is None for r in rows),'C5':sum(r.get(role)==1 for r in rows),'J5':sum(r.get('J5',{}).get(role)==1 for r in rows)} for role in ROLES},'paired':statistics(rows)}
def report(rows):
 result={'pooled':table(rows),'strata':{},'deletions':{}}
 for lang in ('en','fi'):
  result['strata'][lang]=table([r for r in rows if r['language']==lang])
  for rep in range(4):
   q=[r for r in rows if r['language']==lang and r['replica']==rep]
   result['strata'][f'{lang}/{rep}']=table(q)
   for book in sorted({x['book'] for x in rows}):
    result['strata'][f'{lang}/{rep}/{book}']=table([r for r in q if r['book']==book])
   result['deletions'][f'{lang}/{rep}']=table([r for r in rows if (r['language'],r['replica'])!=(lang,rep)])
 for rep in range(4):result['deletions'][f'both/{rep}']=table([r for r in rows if r['replica']!=rep])
 for book in sorted({x['book'] for x in rows}):result['deletions'][f'book/{book}']=table([r for r in rows if r['book']!=book])
 return result

def markdown(rep):
 lines=['| Selection | n | 00 | 01 | 10 | 11 | Difference | p |','|---|---:|---:|---:|---:|---:|---:|---:|']
 for label,t in [('pooled',rep['pooled'])]+list(rep['strata'].items())+list(rep['deletions'].items()):
  q=t['paired']['DP24-K0'];fmt=lambda x:'undefined' if x is None else format(x,'.10g')
  lines.append('| '+str(label)+' | '+str(q['n'])+' | '+' | '.join(map(str,q['counts']))+' | '+fmt(q['difference'])+' | '+fmt(q['p'])+' |')
 return '\n'.join(lines)+'\n'

def uncertainty(rows,draws=2000,seed=70020261030):
    groups=collections.defaultdict(list)
    for r in rows:groups[(r['language'],r['replica'],r['book'])].append(r)
    rng=random.Random(seed);sim={}
    for key,items in sorted(groups.items()):
        samples=[]
        for _ in range(draws):
            totals=[[0,0] for _ in COMPARISONS]
            for _ in items:
                row=items[rng.randrange(len(items))]
                for ix,(a,b) in enumerate(COMPARISONS):
                    if row.get(a) is not None and row.get(b) is not None:
                        totals[ix][0]+=row[a]-row[b];totals[ix][1]+=1
            samples.append(totals)
        sim[key]=samples
    subsets={'pooled':lambda k:True}
    for lang in ('en','fi'):
        subsets[lang]=lambda k,lang=lang:k[0]==lang
        for rep in range(4):
            subsets[f'{lang}/{rep}']=lambda k,lang=lang,rep=rep:k[:2]==(lang,rep)
            subsets[f'delete/{lang}/{rep}']=lambda k,lang=lang,rep=rep:k[:2]!=(lang,rep)
            for book in sorted({x[2] for x in groups}):subsets[f'{lang}/{rep}/{book}']=lambda k,lang=lang,rep=rep,book=book:k==(lang,rep,book)
    for rep in range(4):subsets[f'delete/both/{rep}']=lambda k,rep=rep:k[1]!=rep
    for book in sorted({x[2] for x in groups}):subsets[f'delete/book/{book}']=lambda k,book=book:k[2]!=book
    out={}
    for label,predicate in subsets.items():
        keys=[k for k in groups if predicate(k)];values={}
        for ix,(a,b) in enumerate(COMPARISONS):
            points=[]
            for i in range(draws):
                n=sum(sim[k][i][ix][1] for k in keys)
                if n:points.append(sum(sim[k][i][ix][0] for k in keys)/n)
            points.sort();values[a+'-'+b]=[points[int(.025*(len(points)-1))],points[int(.975*(len(points)-1))]] if points else None
        out[label]=values
    return {'seed':seed,'draws':draws,'stratum_quotas':{'/'.join(map(str,k)):len(v) for k,v in sorted(groups.items())},'intervals':out,'method':'whole blocks sampled with replacement separately within observed language/replica/book cells; percentile pointwise intervals'}
