"""Separate tabulation and Markdown reconstruction from serialized measurements."""
import json, pathlib, collections
from fractions import Fraction as F
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';rows=json.loads((G/'rows.json').read_text());A=('R_6_3','K0','R_6_3_NULL'); refs=A[1:]; pairs=('00','01','10','11')
def build(excluded=None):
 grouped=collections.defaultdict(dict)
 for row in rows:
  if row['book']!=excluded:grouped[row['trial']][row['id']]=row
 strata=collections.defaultdict(list)
 for block in grouped.values():
  assert set(block)==set(A)
  r=block[A[0]];strata[r['language'],r['book']].append(block)
 z={'status':'SUCCESS','n':len(grouped),'weight_sum':'1','books':{},'contrasts':{}}
 for (lang,book),blocks in sorted(strata.items()):
  n=len(blocks);nb=sum(la==lang for la,b in strata); w=F(1,2*nb*n)
  d={'language':lang,'n':n,'weight_each':str(w),'weight_sum':str(n*w),'arms':{},'paired':{}}
  for arm in A:d['arms'][arm]={metric:sum(block[arm][field] for block in blocks) for metric,field in [('C5','C5'),('J5','J5'),('S2_sum','S2')]}
  for ref in refs:
   ctr=collections.Counter(str(int(g[A[0]]['C5']))+str(int(g[ref]['C5'])) for g in blocks);d['paired'][ref]={p:ctr[p] for p in pairs}
  z['books'][str(book)]=d
 for ref in refs:
  total=0;weighted=F(0)
  for (lang,b),blocks in strata.items():
   delta=sum(int(g[A[0]]['C5'])-int(g[ref]['C5']) for g in blocks);total+=delta
   weighted+=F(delta,2*sum(l==lang for l,b in strata)*len(blocks))
  z['contrasts'][ref]={'allocation':str(F(total,len(grouped))),'equal_book':str(weighted)}
 return z
z=build();z['deletions']={str(b):build(b) for b in sorted({r['book'] for r in rows})};z['languages']={}
for l in ('en','fi'):
 sub=[v for v in z['books'].values() if v['language']==l];z['languages'][l]={'n':sum(v['n'] for v in sub),'arms':{a:{k:sum(v['arms'][a][k] for v in sub) for k in ('C5','J5','S2_sum')} for a in A},'paired':{}}
 z['languages'][l]['paired']={ref:{k:sum(v['paired'][ref][k] for v in sub) for k in pairs} for ref in refs}
expected=json.loads((G/'census/tables.json').read_text());assert z==expected
# Independently construct the complete published Markdown from rebuilt values.
lines=['# Census table','','Status: SUCCESS','','| Reference | Allocation | Equal book |','|---|---:|---:|']
for ref in refs:lines.append('| {} | {} | {} |'.format(ref,z['contrasts'][ref]['allocation'],z['contrasts'][ref]['equal_book']))
lines+=['','C5/J5/S2 sums are ordered R_6_3, K0, R_6_3_NULL. Paired outcomes are 00/01/10/11.','','| Book | Language | n | C5 | J5 | S2 sum | vs K0 | vs null | Weight per block |','|---:|---|---:|---|---|---|---|---|---|']
for b,v in z['books'].items():
 vals=['/'.join(str(v['arms'][a][k]) for a in A) for k in ('C5','J5','S2_sum')]+['/'.join(str(v['paired'][r][p]) for p in pairs) for r in refs]
 lines.append('| {} | {} | {} | {} | {} |'.format(b,v['language'],v['n'],' | '.join(vals),v['weight_each']))
lines+=['','| Deleted book | Retained n | Weight sum | K0 allocation / equal book | Null allocation / equal book |','|---:|---:|---:|---|---|']
for b,v in z['deletions'].items():
 x=v['contrasts']['K0'];y=v['contrasts']['R_6_3_NULL'];lines.append('| {} | {} | {} | {} / {} | {} / {} |'.format(b,v['n'],v['weight_sum'],x['allocation'],x['equal_book'],y['allocation'],y['equal_book']))
markdown='\n'.join(lines)+'\n';assert markdown==(G/'census/table.md').read_text()
out=G/'separate_rebuild';out.mkdir(exist_ok=True);(out/'tables.json').write_text(json.dumps(z,sort_keys=True,indent=2)+'\n');(out/'table.md').write_text(markdown)
(D/'INDEPENDENT_REBUILD.json').write_text(json.dumps({'status':'PASS','source':'serialized own rows','full_json_equal':True,'full_markdown_equal':True},indent=2)+'\n');print('independent full JSON and Markdown PASS')
