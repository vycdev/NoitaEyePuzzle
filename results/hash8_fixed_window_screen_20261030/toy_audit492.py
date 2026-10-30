import json
from pathlib import Path
from physical import codec
D=Path(__file__).resolve().parent
q=[x for x in json.loads((D/'INHERITED_TOYS.json').read_text()) if x['id']=='HASH8']
for x in q:
 k=x['k']; assert codec(k,x['roundtrip'])==x['cipher'];assert codec(k,x['cipher'],True)==x['roundtrip']
 for a,b in [('p','c'),('q','d')]:assert codec(k,x[a]+x['w'])[len(x[a]):]==x[b]
 for w in (4,6,8,12,16):
  k={**x['k'],'window':w}
  for a in ('p','q','w','roundtrip'):
   p=x[a];c=codec(k,p);assert codec(k,c,True)==p and all(a!=b for a,b in zip(c,c[1:]))
print(json.dumps({'inherited_hash8_toys':len(q),'inherited_cipher_and_both_continuations':'exact','independent_python_variant_sequences':len(q)*5*4,'both_alphabet_sizes':sorted({x['k']['A'] for x in q})}))
