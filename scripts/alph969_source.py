"""Conditioned delayed-three source; all used letters are verbatim public prose."""
from alph969_common import *
import urllib.request
CACHE={}
def sources():
 old=read(ROOT/'results/alphabet_967_20261103/SOURCE_FREEZE.json');excluded=set(old['excluded_book_ids'])|set(flatten(list(old['chosen'].values())))
 candidates={'English':[4980,2917,7524,1581,2199,2839,4232,2203,2816], 'Finnish':[79313,78699,79209,78667,78648,78008]}
 assert not excluded.intersection(flatten(list(candidates.values())))
 write(R/'SOURCE_FREEZE.json',dict(candidates=candidates,excluded_book_ids=sorted(excluded),audit=old['audit']+[dict(path='results/alphabet_967_20261103/SOURCE_FREEZE.json',sha256=sha(ROOT/'results/alphabet_967_20261103/SOURCE_FREEZE.json'))],selection='First six validated prose books per language; metadata/length validation only; first two pilot, next four gate, frozen before any plant. Coverage and mismatch use first pilot book with distinct seeds.',normalization='lower() and exact alphabet retain; A30P contains space as967.',before_generation=True,M66='No M66 source receipt is present in this clone; prohibited step968 paths are not accessed. Newly selected public IDs are independently chosen; disjointness with unpublished968 sources remains unverified.'))
 rows=[];chosen={}
 for lang,bids in candidates.items():
  chosen[lang]=[]
  for bid in bids:
   url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p=G/'books'/f'pg{bid}.txt'
   if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=40).read())
   raw=p.read_text(encoding='utf-8-sig');la=re.search(r'^Language:\s*(.*)',raw,re.M);a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert la and a and z,(bid,'metadata')
   if lang not in la[1]:rows.append(dict(book=bid,rejected='Language '+la[1],url=url,sha256=sha(p)));continue
   body=raw[a.end():z.start()];norm={}
   for alpha in ALPH:
    text=strip(body,alpha);out=G/'books'/f'{alpha}_{bid}.txt';out.write_text(text);norm[alpha]=dict(sha256=sha(out),characters=len(text))
   assert min(n['characters']for n in norm.values())>10000
   rows.append(dict(book=bid,url=url,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1],language=lang,raw_sha256=sha(p),normalized=norm));chosen[lang].append(bid);clock('source_checkpoint',book=bid,language=lang)
   if len(chosen[lang])==6:break
  assert len(chosen[lang])==6,(lang,chosen)
 write(R/'SOURCES.json',dict(books=rows,chosen=chosen,pilot={k:v[:2]for k,v in chosen.items()},gate={k:v[2:]for k,v in chosen.items()},freeze_sha256=sha(R/'SOURCE_FREEZE.json')))
def packet(alpha,bid,seed,conditioned=True):
 if(alpha,bid)not in CACHE:CACHE[alpha,bid]=(G/'books'/f'{alpha}_{bid}.txt').read_text()
 text=CACHE[alpha,bid];rng=random.Random(seed);pt=[[None]*n for n in L];windows=[]
 def window(n,prefix='',exclude=()):
  if prefix:
   sites=[m.start()for m in re.finditer('(?='+re.escape(prefix)+')',text)if m.start()+n<len(text)]
   assert sites,('CONDITIONED_PREFIX_ABSENT',prefix)
   sites=[s for s in sites if n<=len(prefix)or text[s+len(prefix)]not in exclude];assert sites
   off=rng.choice(sites)
  else:
   for _ in range(10000):
    off=rng.randrange(len(text)-n)
    if text[off]not in exclude:break
   else:raise RuntimeError('FORK_WINDOW_EXHAUSTED')
  return text[off:off+n],dict(book=bid,alphabet=alpha,offset=off,length=n)
 def put(b,s,part,w):
  for j,c in enumerate(part):
   assert pt[b][s+j]is None or pt[b][s+j]==c,('OVERLAP',b,s,j)
   pt[b][s+j]=c
  windows.append(dict(body=b,start=s,**w))
 def grow(node,start,exclude=()):
  if isinstance(node,int):ids,end,children=[node],L[node],[]
  else:ids,end,children=node
  # Only opening trie is assigned here; body suffix remains for conditioned blocks.
  if not children:end=min(end,OPEN[ids[0]]+1)
  part,w=window(end-start,exclude=exclude)
  for b in ids:put(b,start,part,w)
  used=[]
  for child in children:used.append(grow(child,end,used))
  return part[0]
 grow(TOPO,0);pairs=[];contexts=[]
 for gi in [0,1,2,4,3]:
  bodies,starts=GROUPS[gi];n=37 if conditioned else 34;pre=3 if conditioned else 0;required={}
  for b,s in zip(bodies,starts):
   for j,c in enumerate(pt[b][s-pre:s+34]):
    if c is not None:assert j not in required or required[j]==c;required[j]=c
  assert sorted(required)==list(range(len(required))),('NONPREFIX_OVERLAP',gi,required)
  prefix=''.join(required.values());part,w=window(n,prefix)
  for b,s in zip(bodies,starts):put(b,s-pre,part,w)
  for i,b in enumerate(bodies):
   for j in range(i+1,len(bodies)):
    pairs.append([b,starts[i],bodies[j],starts[j],34]);contexts.append([b,starts[i]-pre,bodies[j],starts[j]-pre,n])
 for b,row in enumerate(pt):
  j=0
  while j<L[b]:
   if row[j]is not None:j+=1;continue
   s=j
   while j<L[b]and row[j]is None:j+=1
   part,w=window(j-s);put(b,s,part,w)
 out=[''.join(r)for r in pt];code=[[ALPH[alpha].index(c)for c in row]for row in out];validate_framing(code)
 for b,s,c,t,n in contexts:assert code[b][s:s+n]==code[c][t:t+n]
 assert len(pairs)==18
 return dict(plaintext=code,text=out,pairs=pairs,contexts=contexts,windows=windows,seed=seed,book=bid,alphabet=alpha,conditioned=conditioned)
def provenance(src):
 text=CACHE.setdefault((src['alphabet'],src['book']),(G/'books'/f'{src["alphabet"]}_{src["book"]}.txt').read_text());replay=[[None]*n for n in L]
 for w in src['windows']:
  part=text[w['offset']:w['offset']+w['length']];b=w['body'];s=w['start']
  for i,c in enumerate(part):assert replay[b][s+i]in(None,c);replay[b][s+i]=c
 assert [''.join(r)for r in replay]==src['text'];return 1027
if __name__=='__main__':stage('sources',sources)
