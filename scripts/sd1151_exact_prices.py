"""Exact necessary opening-conditioning prices in the uniform-key/source prior."""
from sd1151_sourcesat import *
from fractions import Fraction

def last_segments():
 classes,_=union_geometry();loc=collections.defaultdict(list)
 for b,row in enumerate(classes):
  for t,r in enumerate(row):loc[r].append((b,t))
 assigned=set();out={}
 for b,row in enumerate(classes):
  t=0
  while t<len(row):
   r=row[t]
   if r in assigned:t+=1;continue
   seq=[r]
   while t+len(seq)<len(row):
    k=len(seq);q=row[t+k]
    if q in assigned or q in seq or loc[q]!=[(bb,tt+k) for bb,tt in loc[r]]:break
    seq.append(q)
   for bb,tt in loc[r]:
    if tt+len(seq)==L[bb]:out[bb]=len(seq)
   assigned.update(seq);t+=len(seq)
 assert set(out)==set(range(9)) and min(out.values())>=4
 return out

def graph_price(variant):
 shift=[0]+[(sum(L[:b]) if variant=='ROTATE_LENGTH' else L[b-1] if variant=='PT_REPLAY' else 1)%49 for b in range(1,9)];parent=list(range(49))
 def root(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 def join(a,b):parent[root(b)]=root(a)
 for i,j,f in TREE:
  for t in range(f):join((t+shift[i])%49,(t+shift[j])%49)
 for t,e in enumerate(MASK):
  if e:join((t+shift[0])%49,(t+shift[1])%49)
 components=len({root(x) for x in range(49)});rank=49-components
 return dict(id='CK_'+variant,necessary_key_equalities_rank=rank,components=components,opening_key_probability_exact=f'83^-{rank}',necessary_price_bits=rank*math.log2(83),whole_opening_event_exact=components==1,proof='Shared plaintext at each opening/fork/mask-equal cell cancels the same public bank value; the corresponding paid dials must agree. Union-find gives exactly rank independent equalities among49uniformF83dials. If all dials connect, source inequalities also guarantee every required unequal opening cell.')

def main():
 clock('exact_prices_before');rows=[graph_price(v) for v in ('ROTATE_LENGTH','PT_REPLAY','CT_REPLAY_ONE')]
 rows += [dict(id='CK_CT_FIRST',opening_probability_exact='1/83',necessary_price_bits=math.log2(83),proof='All bodies share first source rank and opening dial0. Equality of the first two body openings forces the first ciphertext glyph0; this fixes exactly one uniform dial. All later first-glyph carries then vanish.'),dict(id='CK_CT_LAST',opening_probability_exact='83^-8',necessary_price_bits=8*math.log2(83),proof='Common source/opening dials force every incoming ciphertext-last cut to0. The eight preceding body-final cells use distinct dials43,44,7,1,34,19,12,11. For any fixed source each chart is bijective and fixes exactly one value of that dial. These eight equalities are necessary and sufficient for the opening tree/mask.'),dict(id='CK_CT_TAIL4',necessary_price_bits=math.log2(83),proof='The first body has identity chart and four distinct final dials. Its zero tail4sum fixes one uniform dial; all further primer conditions can only cost more.'),dict(id='CK_CT_SUM',necessary_price_bits=math.log2(83),proof='The first body has identity chart. Its total is a nonconstant linear form in49uniform dials; at least one dial has nonzero multiplicity mod83. The required zero whole-body primer costs exactly1/83for this first condition.')]
 lengths=last_segments();books=read(R/'PRICE_SOURCES1151.json')['books']
 for variant in ('PT_LAST','PT_TAIL4'):
  pp=[]
  for book in books:
   text=(ROOT/book['normalized']['path']).read_text();a=[ABC.index(c) for c in text];prod=Fraction(1);terms=[]
   for b in range(8):
    n=lengths[b];den=len(a)-n+1
    num=sum(x==0 for x in a[n-1:]) if variant=='PT_LAST' else sum(sum(a[i:i+4])%83==0 for i in range(n-4,len(a)-3))
    prod*=Fraction(num,den);terms.append(dict(body=b,suffix_window=n,numerator=num,denominator=den))
   pp.append((prod,dict(book=book['book'],terms=terms,probability_numerator=str(prod.numerator),probability_denominator=str(prod.denominator))))
  p=sum((z for z,r in pp),Fraction())/len(pp);rows.append(dict(id='CK_'+variant,opening_probability_exact_numerator=str(p.numerator),opening_probability_exact_denominator=str(p.denominator),necessary_price_bits=-math.log2(float(p)),book_terms=[r for p,r in pp],proof='In the declared original-window prose prior, all eight body suffix runs are separate unshared windows and contain no fork/mask inequality. Their independent uniform offsets give the exact finite-book probability that each plaintext primer is0. Average the products over the four uniformly chosen books. This is an exact opening-only price, a lower bound on the full-contract price.'))
 doc=read(R/'CONDITIONING_PRICE1151.json');by={r['id']:r for r in rows}
 for r in doc['rows']:
  if r['id'] in by:
   r['exact_necessary_opening_price']=by[r['id']];r['conditioning_price_bits_interval95'][0]=max(r['conditioning_price_bits_interval95'][0],by[r['id']]['necessary_price_bits'])
 write(R/'EXACT_OPENING_PRICES1151.json',dict(rows=rows,source_suffix_lengths=lengths,qualification='These are exact prices or lower bounds for necessary opening events, not refutations and not complete1054probabilities. They are not added to the sampled full-contract cost (which already includes them).'));write(R/'CONDITIONING_PRICE1151.json',doc)
 clock('exact_prices_complete',prices={r['id']:r['necessary_price_bits'] for r in rows})
if __name__=='__main__':main()
