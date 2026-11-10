"""Ten fresh plants per support level; exact reader-route freedom certificates."""
from sb1250_model import *
clock('stage1_reader_probes');rows=[];certified=0
for s in (2,4,8,16,24,32,48,83):
 cases=[]
 for i in range(10):
  seed=1250000000000+s*100+i;p,a=plant('EN'if i%2==0 else'FI',seed,s);k=a['key'];hit,bhit=probes(a['plaintext'],k);unseen=[p['n']-len(h)for h in hit];support_unseen=[sum(j!=v and j not in hit[z]for j,v in enumerate(T))for z,T in enumerate(k['T'])];alternative=None
  # Explicit legal completions of unqueried rows, never infer freedom just from nonuse.
  for z,T in enumerate(k['T']):
   sites=[j for j,v in enumerate(T)if j not in hit[z]and j!=v]
   if len(sites)>=2:
    kk=dict(k,T=[r[:]for r in k['T']]);x,y=sites[:2];kk['T'][z][x],kk['T'][z][y]=kk['T'][z][y],kk['T'][z][x]
    if sum(j!=v for j,v in enumerate(kk['T'][z]))<=s and encode(a['plaintext'],kk)==p['ciphertext']:
     alternative=dict(letter=z,rows=[x,y],key_sha256=sha(json.dumps(kk,sort_keys=True).encode()));certified+=1;break
  cases.append(dict(seed=seed,language=a['language'],probed_per_letter=[len(h)for h in hit],B_probed=len(bhit),unprobed_rows_total=sum(unseen),unprobed_active_rows=sum(support_unseen),alternative=alternative,input_sha256=sha(json.dumps(p,sort_keys=True).encode())))
 rows.append(dict(s=s,cases=cases,unprobed_rows_mean=sum(x['unprobed_rows_total']for x in cases)/10,unprobed_rows_range=[min(x['unprobed_rows_total']for x in cases),max(x['unprobed_rows_total']for x in cases)],mean_probed_per_letter=sum(sum(x['probed_per_letter'])for x in cases)/270,alternative_cases=sum(x['alternative']is not None for x in cases)))
dump('PROBES1250',dict(utc=utc(),plants=80,rows=rows,certified_alternatives=certified,definition='For every emitted glyph, walk its reader backwards through every prior pulled move. Count each T input row once per letter. A changed unqueried completion is certified only with a permutation, support bound, and exact full replay. No fitted key used.'))
clock('stage1_complete');checkpoint('Stage1 reader probe budget on80 fresh synthetic packets')
