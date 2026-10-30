#!/Users/vycdev/eyeloop/venv/bin/python
import collections,json,pathlib
from fractions import Fraction
import measure690 as m

def write(rows,arms,path):
 result=m.tables(rows,arms,validate=True); reference=result['masks']['reference'];ext={}
 stats,_,_=m.build(rows,arms);result['per_book']={}
 for l,books in m.BOOKS.items():
  for book in books:
   result['per_book'][str(book)]={'language':l,'arms':{a:{k:stats[('m',a,l,book)][k] for k in ('n','C','E')} for a in arms}}
 for scope in ('all','en','fi'):
  for pair,r in reference[scope]['contrasts'].items():
   for event in ('C','E'):
    for weight in ('allocation','equal_book'):
     ref=r[event][weight]; values=[];undefined=[]
     for mask,scopes in result['masks'].items():
      if mask=='reference':continue
      v=scopes[scope]['contrasts'][pair][event][weight]
      if v is None:undefined.append(mask)
      else:values.append((Fraction(v),mask))
     key=' / '.join((scope,pair,event,weight)); x={'reference':ref,'undefined_masks':undefined}
     if values:
      lo=min(v for v,k in values);hi=max(v for v,k in values)
      x.update(minimum=str(lo),maximum=str(hi),minimum_masks=[k for v,k in values if v==lo],maximum_masks=[k for v,k in values if v==hi])
      if ref is not None:
       original=Fraction(ref);x['sign_reversals']=[k for v,k in values if v*original<0];x['ties']=[k for v,k in values if v==0];x['changes']={k:str(v-original) for v,k in values}
     ext[key]=x
 result['extrema']=ext
 path.mkdir(parents=True,exist_ok=True); (path/'TABLES.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
 md=['# Three-book deletion results','','Rates and contrasts are exact fractions; transitions are arm then reference (00, 01, 10, 11).','','| Scope | Contrast | Event | Weight | Reference | Minimum | Maximum | Sign reversals | Zero ties | Undefined |','|---|---|---|---|---:|---:|---:|---:|---:|---:|']
 for k,x in ext.items():
  scope,pair,event,weight=k.split(' / ');md.append(f"| {scope} | {pair} | {event} | {weight} | {x.get('reference')} | {x.get('minimum')} | {x.get('maximum')} | {len(x.get('sign_reversals',[]))} | {len(x.get('ties',[]))} | {len(x['undefined_masks'])} |")
 (path/'TABLES.md').write_text('\n'.join(md)+'\n')
 return result

def audit(rows,arms,result):
 # Separate literal filter/aggregation; no sufficient-statistic code used.
 for b,v in result['per_book'].items():
  for a in arms:
   rr=[r for r in rows if r['book']==int(b) and r['lang']==v['language'] and r['arm']==a]
   assert v['arms'][a]=={'n':len(rr),'C':sum(r['C'] for r in rr),'E':sum(r['E'] for r in rr)}
 pairs=[(a,'K0') for a in arms if a not in ('K0','R_6_3_NULL')]
 if 'R_6_3_NULL' in arms:pairs.append(('R_6_3','R_6_3_NULL'))
 for mask,scopes in result['masks'].items():
  excluded=set(map(int,mask.split(','))) if mask!='reference' else set()
  for scope,v in scopes.items():
   chosen=[r for r in rows if r['book'] not in excluded and (scope=='all' or r['lang']==scope)]
   g=collections.defaultdict(dict)
   for r in chosen:g[r['trial']][r['arm']]=r
   for a in arms:
    rr=[x for x in chosen if x['arm']==a];actual=v['marginals'][a]
    assert actual['n']==len(rr) and all(actual[e]==sum(x[e] for x in rr) for e in ('C','E'))
   for a,b in pairs:
    pairs2=[(q[a],q[b]) for q in g.values() if a in q and b in q]; out=v['contrasts'][a+' minus '+b];assert out['n']==len(pairs2)
    for e in ('C','E'):
     cnt=collections.Counter(str(x[e])+str(y[e]) for x,y in pairs2)
     assert all(out[e]['transitions'][k]==cnt[k] for k in ('00','01','10','11'))
     diff=Fraction(cnt['10']-cnt['01'],len(pairs2)) if pairs2 else None
     assert out[e]['allocation']==(str(diff) if diff is not None else None)
     langs=('en','fi') if scope=='all' else (scope,); books={l:[b for b in m.BOOKS[l] if b not in excluded] for l in langs};terms=[]
     if all(books.values()):
      for l in langs:
       for book in books[l]:
        p=[(x,y) for x,y in pairs2 if x['lang']==l and x['book']==book]
        if not p:terms=[];break
        terms.append(Fraction(sum(x[e]-y[e] for x,y in p),len(langs)*len(books[l])*len(p)))
       if not terms:break
     equal=sum(terms,Fraction()) if terms else None
     assert out[e]['equal_book']==(str(equal) if equal is not None else None)
 return True
