import census as c, collections, itertools, json, pathlib, time
from fractions import Fraction

def graph2(S,H):
 edges=[];by_pair=collections.defaultdict(set); extras=0
 for n,h in enumerate(H):
  extras+=((h['i'],h['j'],h['start'],h['other_start'],h['length']) not in c.BASE)
  f=dict(h['arrows']);r={y:x for x,y in f.items()};by_pair[h['i'],h['j']].add(h['offset'])
  edges.append(dict(a=h['i'],b=h['j'],lo=h['start'],hi=h['end'],d=h['offset'],map=f,k=n*2))
  edges.append(dict(a=h['j'],b=h['i'],lo=h['other_start'],hi=h['other_end'],d=-h['offset'],map=r,k=n*2+1))
 nc=0
 for i,j in itertools.combinations(range(len(H)),2):
  h,g=H[i],H[j];x=(h['i'],h['j'],h['start'],h['other_start'],h['length']);y=(g['i'],g['j'],g['start'],g['other_start'],g['length'])
  if x in c.BASE and y in c.BASE:continue
  f=dict(h['arrows']);z=dict(g['arrows'])
  nc+=sum(f[z[v]]!=z[f[v]] for v in range(83) if v in f and v in z and z[v] in f and f[v] in z)
 outgoing={i:[e for e in edges if e['a']==i] for i in range(9)};best=fail=0
 for e in edges:
  for f in outgoing[e['b']]:
   if f['b']==e['a']:continue
   for g in outgoing[f['b']]:
    if g['b']!=e['a'] or e['d']+f['d']+g['d']!=0:continue
    left=max(e['lo'],f['lo']-e['d'],g['lo']-e['d']-f['d']);right=min(e['hi'],f['hi']-e['d'],g['hi']-e['d']-f['d'])
    labels=set(S[e['a']][left:right]) if left<right else set();bad=sum(g['map'][f['map'][e['map'][v]]]!=v for v in labels);fail+=bad
    if not bad:best=max(best,len(labels))
 count=0
 def walk(root,e,path,offset,lo,hi,first,depth):
  nonlocal count
  if count>=69:return
  for f in outgoing[e['b']]:
   if f['k']==(e['k']^1):continue
   l=max(lo,f['lo']-offset);r=min(hi,f['hi']-offset)
   if l>=r:continue
   if f['b']==root:
    if depth+1<=8 and offset+f['d']==0 and first<(f['k']^1):count+=1
   elif depth+1<8 and f['b']>root and f['b'] not in path:walk(root,f,path|{f['b']},offset+f['d'],l,r,first,depth+1)
   if count>=69:return
 for root in range(9):
  for e in outgoing[root]:
   if e['b']>root:walk(root,e,{root,e['b']},e['d'],e['lo'],e['hi'],e['k'],1)
   if count>=69:break
 return dict(passages=len(H),extras=extras,closures=count,closure_status='AT_LEAST' if count>=69 else 'EXACT',noncommuting=nc,triangle_agreements=best,triangle_failures=fail,max_offsets=max([len(v) for v in by_pair.values()],default=0))

def rational_audit(rows,table):
 groups=collections.defaultdict(dict)
 for r in rows:groups[r['trial']][r['id']]=r
 for drop,actual in [(None,table)]+[(int(k),v) for k,v in table['deletions'].items()]:
  included=[g for g in groups.values() if g['R_6_3']['book']!=drop];books=collections.defaultdict(list)
  for g in included:books[(g['R_6_3']['language'],g['R_6_3']['book'])].append(g)
  assert len(included)==actual['n'];weights=Fraction()
  for (lang,book),gs in books.items():
   B=len({b for l,b in books if l==lang});w=Fraction(1,2*B*len(gs));weights+=w*len(gs);d=actual['books'][str(book)];assert d['n']==len(gs) and Fraction(d['weight_each'])==w and Fraction(d['weight_sum'])==w*len(gs)
   for a in c.ARMS:
    for metric in ('C5','J5'):assert d['arms'][a][metric]==sum(g[a][metric] for g in gs)
    assert d['arms'][a]['S2_sum']==sum(g[a]['S2'] for g in gs)
   for a,b in c.PAIRS:
    for x,y in itertools.product((0,1),repeat=2):assert d['paired'][b][str(x)+str(y)]==sum((g[a]['C5'],g[b]['C5'])==(x,y) for g in gs)
  assert weights==1==Fraction(actual['weight_sum'])
  for a,b in c.PAIRS:
   diffs=[int(g[a]['C5'])-int(g[b]['C5']) for g in included];assert Fraction(sum(diffs),len(diffs))==Fraction(actual['contrasts'][b]['allocation'])
   v=sum((Fraction(sum(int(g[a]['C5'])-int(g[b]['C5']) for g in gs),len(gs)*2*len({bb for ll,bb in books if ll==lang})) for (lang,book),gs in books.items()),Fraction());assert v==Fraction(actual['contrasts'][b]['equal_book'])
 return True

def main():
 c.stamp('validation_before');rows=json.loads((c.G/'rows.json').read_text());tab=json.loads((c.G/'census/tables.json').read_text());assert rational_audit(rows,tab)
 tids,ps=c.load();chosen=[]
 for book in c.BOOKS:chosen.append(next(t for t in tids if c.BOOKS[t%9]==book))
 for lang in ('en','fi'):
  while sum(('en' if t%9<3 else 'fi')==lang for t in chosen)<8:
   chosen.append(next(t for t in tids if t not in chosen and ('en' if t%9<3 else 'fi')==lang))
 assert len(set(chosen))==16 and len({c.BOOKS[t%9] for t in chosen})==9
 saved={(r['trial'],r['id']):r for r in rows};checked=[]
 for t in chosen:
  for arm in c.ARMS:
   p=ps[t,arm];H=c.discover(p['S']);assert H==p['H'];a=graph2(p['S'],H);r=saved[t,arm]
   for k,v in a.items():assert r[k]==v,(t,arm,k,v,r[k])
   j=a['passages']>=18 and a['extras']>=13 and a['closures']>=69 and a['noncommuting']>=119 and a['triangle_agreements']>=25 and a['triangle_failures']==0
   assert j==r['J5'];hit,opp=c.lags2(p['S']);assert hit==r['lag_hits'] and opp==r['lag_opportunities'];C=j and r['doubles']==0 and 45<=sum(hit[:32])<=95 and sum(hit[:4])*144<=6*sum(opp[:4]) and sum(hit[4:8])*144>=8*sum(opp[4:8]);assert C==r['C5'];checked.append([t,arm])
  print('slow blocks',len(checked)//3,flush=True)
 c.stamp('validation_slow_checkpoint')
 # Compare exposed producer rows only after saved own numerical summaries.
 discrepancies=[];seen=0
 for line in open(c.ROOT/'generated/confirmation/scores.jsonl'):
  z=json.loads(line);key=(z['trial'],z['id'])
  if key not in saved:continue
  r=saved[key];seen+=1
  for x,y in [('J5','joint'),('C5','group_corner'),('S2','S2'),('lag_hits','lag_counts'),('lag_opportunities','opportunities'),('passages','passages'),('extras','extras'),('closures','closures'),('noncommuting','noncommuting'),('triangle_agreements','triangle_agreements'),('triangle_failures','triangle_failures'),('max_offsets','max_offsets')]:
   if r[x]!=z[y]:discrepancies.append([key,x,r[x],z[y]])
 assert seen==1536
 rebuilt=c.writer(rows,c.G/'independent_rebuild');assert rebuilt==tab
 assert (c.G/'independent_rebuild/table.md').read_bytes()==(c.G/'census/table.md').read_bytes();assert c.bootstrap(rows)==json.loads((c.G/'bootstrap.json').read_text())
 receipt={'status':'PASS' if not discrepancies else 'DISCREPANCIES','blocks':chosen,'block_count':len(chosen),'packets':checked,'packet_count':len(checked),'every_book':True,'independent_graph_and_discovery':True,'independent_64_lag_arrays_carriers':1536,'rational_all_books_and_deletions':True,'producer_rows_compared_after_summaries':seen,'producer_discrepancies':discrepancies,'table_and_bootstrap_rebuilt':True}
 c.put(c.D/'VALIDATION.json',receipt);c.stamp('validation_checkpoint');print('validation',receipt['status'],flush=True)
if __name__=='__main__':main()
