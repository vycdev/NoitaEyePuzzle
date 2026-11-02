"""Second method: enumerate recursive writer histories without pricing formulas."""
import order912 as s
import collections,functools,itertools,json,math

@functools.lru_cache(None)
def histories(order,prefix):
 n=len(order)
 if n==1:return {():s.F(1)}
 mask=sum(1<<b for b in order)
 if n<=3:return {(mask,):s.F(1)}
 splits=[]
 if prefix:
  for b in [1,2,3]:
   if b==1:splits.append(((tuple(order[:b]),tuple(order[b:])),s.F(1,3)))
   else:
    splits.append(((tuple(order[:b]),tuple(order[b:])),s.F(1,6)))
    splits.append((tuple((x,) for x in order[:b])+(tuple(order[b:]),),s.F(1,6)))
 else:
  for k in [2,3]:
   for cuts in itertools.combinations(range(1,n),k-1):
    e=(0,)+cuts+(n,);splits.append((tuple(tuple(order[a:b]) for a,b in zip(e,e[1:])),s.F(1,2*math.comb(n-1,k-1))))
 out=collections.defaultdict(s.F)
 for groups,p in splits:
  children=[histories(group,prefix) for group in groups]
  for combo in itertools.product(*(list(ch.items()) for ch in children)):
   key=tuple(sorted((mask,)+sum((x[0] for x in combo),())));v=p
   for _,w in combo:v*=w
   out[key]+=v
 return dict(out)

def run():
 s.clock('stage4_second_price_method_before');rows=[]
 for law,alpha,name,order in s.settings():
  if alpha is not None:
   expected=s.decimal_copy(s.EYE,order,alpha);actual=s.probability(s.EYE,law,alpha,order);assert abs(float(expected)-actual)<actual*1e-11
   row=dict(id=s.sid(law,alpha,name),method='independent80-digit Decimal all-depth DP',probability=str(expected),relative_difference=abs(float(expected)-actual)/actual)
  else:
   out=collections.defaultdict(s.F);oo=s.draft_orders(law,order)
   for o in oo:
    h=histories(o,law=='EW_PREFIX');assert sum(h.values())==1
    for key,p in h.items():out[key]+=p/len(oo)
   assert sum(out.values())==1
   expected=out.get(s.EYE,s.F(0));actual=s.probability(s.EYE,law,alpha,order,exact=True);assert actual==expected
   # Every supported topology and its multiplicity, not only the Eye target.
   for key,p in out.items():assert p==s.probability(key,law,alpha,order,exact=True)
   row=dict(id=s.sid(law,alpha,name),method='independent exhaustive ordered recursive split-history expansion; sum duplicate topology masks',support_size=len(out),all_support_probabilities_equal=True,normalization_exact=str(sum(out.values())),probability_exact=str(expected))
  rows.append(row);s.write('SECOND_METHOD.json',dict(status='RUNNING',rows=rows));s.clock('stage4_second_method_setting',**row)
 s.write('SECOND_METHOD.json',dict(status='PASS',rows=rows));s.clock('stage4_second_price_method_complete',settings=len(rows))
if __name__=='__main__':run()
