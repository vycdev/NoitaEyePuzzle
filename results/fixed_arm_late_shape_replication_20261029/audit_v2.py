import json,math,statistics,random,time
from fractions import Fraction
from pathlib import Path
from pipeline import *
clock('audit start')
closed=json.loads((P/'CLOSED_STREAM_SEAL.json').read_text());assert sha(G/'main_packets.jsonl')==closed['packets_sha256'] and sha(G/'main_scores.jsonl')==closed['scores_sha256']
ids=json.loads((G/'main_ids.json').read_text());rr=G/'clean_regeneration_v2';rr.mkdir(exist_ok=True)
# Full reconstruction from immutable packet stream; do not reuse score records.
make_scores(G/'main_packets.jsonl',rr/'scores.jsonl')
assert sha(rr/'scores.jsonl')==closed['scores_sha256']
validation_receipt=validate(G/'main_packets.jsonl',rr/'scores.jsonl',ids)
z=aggregate(read(rr/'scores.jsonl'),True);original=json.loads((P/'SUMMARY.json').read_text());assert same(z,original)
# Independent exact tails and Holm reconstruction, plus count denominator and rank audit.
ss=read(rr/'scores.jsonl');by={(x['trial'],x['id']):x for x in ss};ps={}; mismatches=[]
for arm in ARMS[1:]:
 ds=[]
 for t in ids:
  a=by[t,'TB3']['E8_fraction'];b=by[t,arm]['E8_fraction'];
  if a and b:ds.append(Fraction(*a)-Fraction(*b))
 pos=sum(x>0 for x in ds);neg=sum(x<0 for x in ds);n=pos+neg
 p=Fraction(sum(math.comb(n,k) for k in range(pos,n+1)),2**n);ps[arm]=p
 reported=z['directional'][arm]
 if (pos,neg,len(ds)-n,p.numerator,p.denominator)!=(reported['positive'],reported['negative'],reported['ties'],Fraction(reported['numerator'],reported['denominator']).numerator,Fraction(reported['numerator'],reported['denominator']).denominator):mismatches.append('sign '+arm)
order=sorted(ps,key=lambda a:(ps[a],a));last=Fraction(0)
for i,a in enumerate(order):
 last=max(last,min(Fraction(1),(2-i)*ps[a]));
 if not math.isclose(float(last),z['directional'][a]['holm_p'],abs_tol=1e-9,rel_tol=1e-10):mismatches.append('holm '+a)
for a in ARMS:
 for lang in ['all','en','fi']:
  rows=[x for x in ss if x['id']==a and (lang=='all' or x['language']==lang)];cell=z['cells'][a][lang]
  for i,(lo,hi) in enumerate(EDGES):
   c=sum(sum(x['lag_counts'][lo:hi]) for x in rows);o=sum(sum(x['opportunities'][lo:hi]) for x in rows)
   if (c,o)!=(cell['pooled_counts'][i],cell['pooled_opportunities'][i]):mismatches.append(f'denominator {a} {lang} {i}')
  for k in NAMES:
   x=sorted(dec(r[k]) for r in rows if r[k] is not None); n=len(x)
   if n and cell[k]['ranks']!=[math.ceil(.025*n),math.ceil(.975*n)]:mismatches.append(f'rank {a} {lang} {k}')
# Exact independent fractions and an alternative weighted regression on every row.
for row in ss:
 C=row['bins'];O=row['bin_opportunities'];n=sum(C[:4]);
 if n and all(O[:4]):
  for k,v in [('early',Fraction(C[0],n)),('late',Fraction(C[3],n))]:
   if not math.isclose(float(v),row[k],abs_tol=1e-9,rel_tol=1e-10):mismatches.append(f'{k} {row["trial"]}')
  xs=[2.5,6.5,12.5,24.5];ys=[math.log((c+.5)/o) for c,o in zip(C,O)];w=O[:4];sw=sum(w);sx=sum(x*y for x,y in zip(xs,w));sy=sum(x*y for x,y in zip(ys,w));sxx=sum(y*x*x for x,y in zip(xs,w));sxy=sum(n*x*y for n,x,y in zip(w,xs,ys));slope=(sw*sxy-sx*sy)/(sw*sxx-sx*sx)
  if not math.isclose(slope,row['slope'],abs_tol=1e-9,rel_tol=1e-10):mismatches.append('slope')
  plateau=Fraction(sum(C[1:4]),sum(O[1:4]));near=Fraction(sum(C[1:3]),sum(O[1:3]));expected=None
  if plateau and near:
   numer=Fraction(C[0],O[0])/plateau;denom=Fraction(C[3],O[3])/near
   expected=float(numer/denom) if denom else (float('inf') if numer else None)
  got=dec(row['ratio'])
  if not (expected==got or (expected is not None and got is not None and math.isclose(expected,got,abs_tol=1e-9,rel_tol=1e-10))):mismatches.append('ratio')
assert not mismatches,mismatches
# Preselected eight whole groups: regenerate only their source/key and packet streams.
runnode(G/'replay_ids.json',rr/'replay_packets.jsonl'); replay=read(rr/'replay_packets.jsonl');expected=[q for q in read(G/'main_packets.jsonl') if q['trial'] in json.loads((G/'replay_ids.json').read_text())]
assert replay==expected
out={'status':'PASS','full_scores_sha256':sha(rr/'scores.jsonl'),'full_physical_validation':validation_receipt,'preselected_replay_groups':8,'replayed_packets':len(replay),'replay_sha256':sha(rr/'replay_packets.jsonl'),'rational_sign_holm':'PASS','lag_denominators_quantile_ranks':'PASS','all_155_marginals':'PASS','mismatches':mismatches,'tolerance':'absolute 1e-9 plus relative 1e-10'}
dump(P/'AUDIT.json',out);clock('audit checkpoint')
