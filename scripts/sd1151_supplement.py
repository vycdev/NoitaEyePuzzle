"""Additional exact witnesses after propagation repair; old caps preserved."""
from sd1151_backtrack import *
from sd1151_free import subkey
from sd1151_reference import verify
from sd1151_exact_prices import last_segments
from fractions import Fraction

def pt_sum_bound():
 lengths=last_segments();books=read(R/'PRICE_SOURCES1151.json')['books'];pp=[];terms=[]
 for book in books:
  a=[ABC.index(c) for c in (ROOT/book['normalized']['path']).read_text()];prod=Fraction(1);bb=[]
  for b in range(8):
   n=lengths[b];counts=[0]*83;s=sum(a[:n]);counts[s%83]+=1
   for j in range(n,len(a)):s+=a[j]-a[j-n];counts[s%83]+=1
   q=Fraction(max(counts),len(a)-n+1);prod*=q;bb.append(dict(body=b,suffix=n,maximum_residue_count=max(counts),offsets=len(a)-n+1))
  pp.append(prod);terms.append(dict(book=book['book'],terms=bb))
 p=sum(pp,Fraction())/len(pp);r=dict(id='CK_PT_SUM',necessary_price_bits=-math.log2(float(p)),opening_probability_upper_numerator=str(p.numerator),opening_probability_upper_denominator=str(p.denominator),book_terms=terms,proof='Condition on all non-suffix source windows. Each of eight unshared suffixes must hit one specified total-rank residue. Its probability is at most its exact maximum residue frequency under uniform offsets. Independent suffixes multiply; average over the four fixed prose books. Thus this is a rigorous necessary opening cost, independent of any unknown key.')
 d=read(R/'EXACT_OPENING_PRICES1151.json');d['rows']=[x for x in d['rows'] if x['id']!=r['id']]+[r];write(R/'EXACT_OPENING_PRICES1151.json',d);d=read(R/'CONDITIONING_PRICE1151.json')
 for x in d['rows']:
  if x['id']==r['id']:x['exact_necessary_opening_price']=r;x['conditioning_price_bits_interval95'][0]=max(x['conditioning_price_bits_interval95'][0],r['necessary_price_bits'])
 write(R/'CONDITIONING_PRICE1151.json',d)

def main():
 clock('source_supplement_before');pt_sum_bound();rows=[]
 for name,index in [('CK_CT_LAST',15),('CK_CT_TAIL4',16)]:
  key=subkey(name) or draw(name,1151070000+100*index);z,r=construct(name,key,[book_pool()[0]],seconds=30,seed=1151070000+100*index,leaf_limit=4)
  if z:
   verify(z);p=G/f'witnesses/supplement_{name}_G_NAT.json';write(p,z);r.update(verdict='WITNESS',artifact=pin(p),grammar='G_NAT')
  else:r['verdict']='CAP'
  rows.append(dict(id=name,**r));print('SUPPLEMENT',name,r['verdict'],r.get('prunes'),flush=True)
 write(R/'SOURCE_SUPPLEMENT2_1151.json',dict(rows=rows,qualification='Same encoders, grammar, full contract and legal key space. Exact early-primer propagation repairs the finite source search. These are separate bounded witness queries; earlier CAP calls remain recorded. No recovery seed or Eye input is used.'));clock('source_supplement_complete')
if __name__=='__main__':main()
