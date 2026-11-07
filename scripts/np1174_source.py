"""Continuous natural prose windows, selected by exact plaintext opening tree.

No phase key, ciphertext, decoder result, score, mask or copied core selects a
window. Inherited four-character joins are deliberately not used.
"""
from np1174_solver import *

def continuous(book,seed):
 text=(G/f'books/PG{book}.txt').read_text();rng=random.Random(seed);positions=[i for i in range(len(text)-max(L)) if (i==0 or text[i-1]==' ') and text[i]!=' '];rng.shuffle(positions)
 d20=collections.defaultdict(dict);d24=collections.defaultdict(dict)
 for i in positions:
  d20[text[i:i+20]].setdefault(text[i+20],i);d24[text[i:i+24]].setdefault(text[i+24],i)
 first=collections.defaultdict(list)
 for w,ds in d24.items():
  if len(ds)>=3:first[w[:2]].append((w,list(ds.values())[:3]))
 for w,ds in d20.items():
  if len(ds)<3 or not first[w[:2]]:continue
  aa=next((v for a,v in first[w[:2]] if a[2]!=w[2]),None)
  if aa is None:continue
  siblings9=[i for i in positions if text.startswith(w[:9],i) and text[i+9]!=w[9]]
  if not siblings9:continue
  siblings5={}
  for i in positions:
   if text.startswith(w[:5],i) and text[i+5]!=w[5]:siblings5.setdefault(text[i+5],i)
  if len(siblings5)<2:continue
  sib=list(siblings5.values());ix=aa+[sib[0],siblings9[0],sib[1]]+list(ds.values())[:3]
  pt=[[ABC.index(c) for c in text[i:i+L[b]]] for b,i in enumerate(ix)]
  def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
  assert all(lcp(pt[i],pt[j])==k for i,j,k in TREE)
  return dict(plaintext=pt,windows=[dict(book=book,body=b,offset=i,length=L[b]) for b,i in enumerate(ix)],source='Nine continuous normalized public prose windows; exact 1169 opening tree; no joins; no mask/core-copy/ciphertext conditioning',opening_tree_exact=True)
 raise ValueError(f'Book {book} has no required natural opening tree in complete finite search')

def produce(name,seed,book,tag):
 a=continuous(book,seed);key=key_draw(name,seed);sigma=naming_draw(seed);a.update(name=name,seed=seed,book=book,key=key,sigma=sigma);a['ciphertext']=physical(name,key,sigma,a['plaintext']);assert a['ciphertext']==[[sigma[g] for g in row] for row in independent_encode(name,key,a['plaintext'])]
 ap=G/f'answers/{tag}.json';ip=G/f'inputs/{tag}.json';write(ap,a);write(ip,dict(name=name,ct=a['ciphertext']));return dict(answer=pin(ap),input=pin(ip),seed=seed,book=book,windows=a['windows'],opening_tree_exact=True)
if __name__=='__main__':
 if sys.argv[1]=='preflight':
  rows=[]
  for x in read(R/'SOURCES1174.json')['books']:
   try:
    a=continuous(x['book'],1174200100);rows.append(dict(book=x['book'],status='PASS',windows=a['windows']))
   except ValueError as e:rows.append(dict(book=x['book'],status='NO_TREE',reason=str(e)))
  write(R/'SOURCE_PREFLIGHT1174.json',rows);print(rows,flush=True)
