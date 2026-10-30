"""Separate implementation of tables, resampling, and rendering from compact rows."""
import json,collections,math,random,datetime,time
from pathlib import Path
P=Path('results/dp24_prototype_leverage_20261030');G=P/'generated';data=json.loads((G/'compact_rows.json').read_text());orig=json.loads((P/'CENSUS.json').read_text());orig_u=json.loads((P/'UNCERTAINTY.json').read_text());start=time.monotonic()
roles=['DP24','DP24_NULL','K0','DICE24']; comparisons=[('DP24','K0'),('DP24','DP24_NULL'),('DICE24','DP24')]
def stats(xs,a,b):
 n00=n01=n10=n11=missing=0;ids=[];low=high=0
 for r in xs:
  x,y=r.get(a),r.get(b)
  low+=(0 if x is None else x)-(1 if y is None else y);high+=(1 if x is None else x)-(0 if y is None else y)
  if x is None or y is None:missing+=1;continue
  if x==0 and y==0:n00+=1
  elif x==0 and y==1:n01+=1;ids.append(r['block'])
  elif x==1 and y==0:n10+=1;ids.append(r['block'])
  else:n11+=1
 n=n00+n01+n10+n11
 def tail(pos,neg):
  total=pos+neg;return sum(math.comb(total,j) for j in range(pos,total+1))/2**total
 # Completion tails for this fully observed census; synthetic missing role is separately controlled.
 assert missing==0
 return {'n':n,'missing':missing,'counts':[n00,n01,n10,n11],'difference':(n10-n01)/n if n else None,'p':tail(n10,n01) if n else None,'allocated':len(xs),'bounds':[low/len(xs),high/len(xs)] if xs else [None,None],'p_completion':[tail(n10,n01),tail(n10,n01)] if n else [None,None],'discordant_blocks':ids}
def tab(xs):
 languages=dict(collections.Counter(x['language'] for x in xs));books=dict(sorted(collections.Counter(str(x['book']) for x in xs).items())); outcome={}
 for r in roles:outcome[r]={'complete':sum(x.get(r) is not None for x in xs),'failed':sum(x.get(r) is None for x in xs),'C5':sum(x.get(r)==1 for x in xs),'J5':sum(x.get('J5',{}).get(r)==1 for x in xs)}
 paired={};standard={}
 for a,b in comparisons:
  k=a+'-'+b;paired[k]=stats(xs,a,b);aa=stats([x for x in xs if x['language']=='en'],a,b)['difference'];bb=stats([x for x in xs if x['language']=='fi'],a,b)['difference'];standard[k]=(aa+bb)/2 if aa is not None and bb is not None else None
 return {'standardized_50_50':standard,'allocation':len(xs),'weights':{'languages':languages,'books':books},'roles':outcome,'paired':paired}
books=sorted(set(x['book'] for x in data)); rebuilt={'pooled':tab(data),'strata':{},'deletions':{}}
for lang in ('en','fi'):
 rebuilt['strata'][lang]=tab([x for x in data if x['language']==lang])
 for rep in range(4):
  sub=[x for x in data if x['language']==lang and x['replica']==rep]; rebuilt['strata'][f'{lang}/{rep}']=tab(sub)
  for book in books:rebuilt['strata'][f'{lang}/{rep}/{book}']=tab([x for x in sub if x['book']==book])
  rebuilt['deletions'][f'{lang}/{rep}']=tab([x for x in data if (x['language'],x['replica'])!=(lang,rep)])
for rep in range(4):rebuilt['deletions'][f'both/{rep}']=tab([x for x in data if x['replica']!=rep])
for book in books:rebuilt['deletions'][f'book/{book}']=tab([x for x in data if x['book']!=book])
assert rebuilt==orig
# Reproduce draw order and independently aggregate all strata and deletions.
cells=collections.defaultdict(list)
for x in data:cells[(x['language'],x['replica'],x['book'])].append(x)
rng=random.Random(70020261030);draws={}
for k in sorted(cells):
 cell=cells[k];draws[k]=[]
 for z in range(2000):
  counts=[[0,0] for _ in comparisons]
  for i in range(len(cell)):
   x=cell[rng.randrange(len(cell))]
   for j,(a,b) in enumerate(comparisons):
    if x.get(a) is not None and x.get(b) is not None:counts[j][0]+=x[a]-x[b];counts[j][1]+=1
  draws[k].append(counts)
selectors={'pooled':lambda k:True}
for lang in ('en','fi'):
 selectors[lang]=lambda k,lang=lang:k[0]==lang
 for rep in range(4):
  selectors[f'{lang}/{rep}']=lambda k,lang=lang,rep=rep:k[:2]==(lang,rep)
  selectors[f'delete/{lang}/{rep}']=lambda k,lang=lang,rep=rep:k[:2]!=(lang,rep)
  for book in books:selectors[f'{lang}/{rep}/{book}']=lambda k,lang=lang,rep=rep,book=book:k==(lang,rep,book)
for rep in range(4):selectors[f'delete/both/{rep}']=lambda k,rep=rep:k[1]!=rep
for book in books:selectors[f'delete/book/{book}']=lambda k,book=book:k[2]!=book
for label,select in selectors.items():
 keys=[k for k in cells if select(k)]
 for j,(a,b) in enumerate(comparisons):
  vals=[]
  for z in range(2000):
   numerator=sum(draws[k][z][j][0] for k in keys);den=sum(draws[k][z][j][1] for k in keys)
   if den:vals.append(numerator/den)
  vals.sort();ci=[vals[int(.025*(len(vals)-1))],vals[int(.975*(len(vals)-1))]] if vals else None
  assert ci==orig_u['intervals'][label][a+'-'+b],(label,a,b)
# Rebuild original compact markdown byte for byte.
lines=['| Selection | n | 00 | 01 | 10 | 11 | Difference | p |','|---|---:|---:|---:|---:|---:|---:|---:|']
for name,t in [('pooled',rebuilt['pooled'])]+list(rebuilt['strata'].items())+list(rebuilt['deletions'].items()):
 x=t['paired']['DP24-K0'];f=lambda z:'undefined' if z is None else format(z,'.10g');lines.append('| '+name+' | '+str(x['n'])+' | '+' | '.join(map(str,x['counts']))+' | '+f(x['difference'])+' | '+f(x['p'])+' |')
assert '\n'.join(lines)+'\n'==(P/'CENSUS.md').read_text()
(P/'RECONSTRUCTION.json').write_text(json.dumps({'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'seconds':time.monotonic()-start,'canonical_all_strata_and_deletions':True,'all_2000_draw_intervals':True,'markdown_byte_equal':True,'scope':'fully observed actual census; synthetic missing-null checks separate'},indent=2)+'\n');print('PASS',time.monotonic()-start)
