"""Synthetic only: verbatim book windows measured in physical output units."""
from m63r955_common import *
from m63r955_gxmodels import tokens,alphabet,rate
import urllib.request
BOOKS={}
def fetch(bid):
 p=G/'books'/f'pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
 if not p.exists():p.write_bytes(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Public domain cipher control research'}),timeout=40).read())
 raw=p.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert start and end
 lang=re.search(r'^Language:\s*(.*)',raw,re.M);assert lang and lang[1].strip()=='English',(bid,lang[1]if lang else None)
 body=raw[start.end():end.start()].lower();body=body.replace('—',' ').replace('–',' ')
 text=' '.join(re.sub('[^a-z]+',' ',body).split());punct=' '.join(re.sub('[^a-z.,?]+',' ',body).split())
 assert len(text)>20000
 (G/'books'/f'text{bid}.txt').write_text(text);(G/'books'/f'punct{bid}.txt').write_text(punct)
 title=re.search(r'^Title:\s*(.*)',raw,re.M)
 return dict(book=bid,url=url,title=title[1].strip()if title else'',language='English',raw_sha256=sha(p),normalized_sha256=sha(G/'books'/f'text{bid}.txt'),punctuation_sha256=sha(G/'books'/f'punct{bid}.txt'),characters=len(text))
class Book:
 def __init__(self,bid,m):
  self.bid=bid;self.m=m;self.text=(G/'books'/f'{"punct"if m=="PN"else"text"}{bid}.txt').read_text();self.starts=[x.start()for x in re.finditer(r'(?<!\S)\S',self.text)]
 def window(self,prefix,n,trailing,rng,exclude=()):
  if n==0:return'',None
  before=tokens(self.m,prefix);target=len(before)+n
  for attempt in range(20000):
   off=rng.choice(self.starts)if n>=8 else rng.randrange(len(self.text)-2*n-10)
   if off+2*n+10>=len(self.text):continue
   chunk=self.text[off:off+2*n+10]
   for end in range(1,min(len(chunk),2*n+4)+1):
    part=chunk[:end];zs=tokens(self.m,prefix+part)
    if len(zs)>target:break
    if len(zs)!=target or zs[:len(before)]!=before:continue
    if trailing and part[-1]!=' ':continue
    if not trailing and n>=8 and(part[-1]==' 'or self.text[off+end]!=' '):continue
    if zs[len(before)]in exclude:continue
    return part,dict(book=self.bid,offset=off,length=end,physical_units=n,trailing_space=trailing,normalization='punctuation'if self.m=='PN'else'A27')
  raise RuntimeError(('PUBLIC_WINDOW_SEARCH_EXHAUSTED',self.bid,self.m,n,trailing))
def packet(m,bid,seed,key=None):
 bk=BOOKS.setdefault((bid,m),Book(bid,m));rng=random.Random(seed);pt=['']*9;windows=[]
 def grow(node,start,exclude=()):
  if isinstance(node,int):ids,end,children=[node],L[node],[]
  else:ids,end,children=node
  part,w=bk.window(pt[ids[0]],end-start,bool(children),rng,exclude)
  for b in ids:pt[b]+=part;windows.append(dict(body=b,**w))
  used=[]
  for child in children:used.append(grow(child,end,used))
  return tokens(m,pt[ids[0]])[start]
 grow(TOPO,0)
 initial=pt[:];pairs=[];schedule=collections.defaultdict(list)
 for gi,(bodies,starts)in enumerate(GROUPS):
  passage,w=bk.window('',34,True,rng)
  # A word boundary before/after makes variable tokenization and the space
  # checksum independent of the preceding natural window.
  assert len(tokens(m,passage))==34
  for b,s in zip(bodies,starts):schedule[b].append((s,passage,w,gi))
  for i,b in enumerate(bodies):
   for j in range(i+1,len(bodies)):pairs.append([b,starts[i],bodies[j],starts[j],34])
 for b in range(9):
  zs=tokens(m,initial[b]);text=initial[b]
  prefix=None
  for end in range(1,len(text)+1):
   if tokens(m,text[:end])==zs[:OPEN[b]]:prefix=text[:end];break
  assert prefix is not None,(m,b,'opening not at unit boundary')
  new=prefix
  for s,passage,w,gi in sorted(schedule[b])+[(L[b],'',None,-1)]:
   n=s-len(tokens(m,new));exclude=[]
   if len(tokens(m,new))==OPEN[b]:
    exclude=[tokens(m,pt[c])[OPEN[b]]for i,c,f in TREE if i==b and f==OPEN[b]]+[tokens(m,pt[c])[OPEN[b]]for c,j,f in TREE if j==b and f==OPEN[b]]
    if key is not None and m in('D1','D2','GXH')and OPEN[b]==24:
     peers=[c for c in range(3)if c!=b]
     exclude += [tokens(m,pt[c])[24]*rate(m,key[2],c,24)*pow(rate(m,key[2],b,24),-1,83)%83 for c in peers]
   part,wi=bk.window(new,n,bool(passage),rng,exclude)
   new+=part
   if wi:windows.append(dict(body=b,**wi))
   assert len(tokens(m,new))==s
   if passage:
    assert new[-1]==' '
    before=tokens(m,new);new+=passage;assert tokens(m,new)==before+tokens(m,passage)
    windows.append(dict(body=b,group=gi,**w))
  assert len(tokens(m,new))==L[b];pt[b]=new
 code=[tokens(m,s)for s in pt];validate_framing(code)
 for b,s,c,t,n in pairs:assert code[b][s:s+n]==code[c][t:t+n]and s!=t
 return dict(model=m,plaintext=pt,book=bid,seed=seed,pairs=pairs,windows=windows,physical_lengths=L,plaintext_lengths=list(map(len,pt)),framing='18 copied34-output-unit pairs in five classes, exact36 opening forks; variable units measured in ciphertext positions',source_scope='Concatenated verbatim normalized natural-prose book windows; artificial seams, not a continuous document. Tiny header pieces may start within words.')
def sources():
 prior=read(ROOT/'results/naming_nonaffine_20261103/SOURCES.json');paths=[x['path']for x in prior['audit']]+['results/naming_nonaffine_20261103/SOURCES.json','results/marathon62_20261102/SOURCES.json']
 # Explicit source-receipt allowlist only. No948/952 reads.
 old=set();audit=[]
 def walk(v):
  if isinstance(v,dict):
   for k,x in v.items():
    if k in('book','gutenberg_id','pg')and isinstance(x,int):old.add(x)
    if k in('books','excludes_934_943')and isinstance(x,list):old.update(a for a in x if isinstance(a,int))
    walk(x)
  elif isinstance(v,list):
   for x in v:walk(x)
 for p in paths:walk(read(ROOT/p));audit.append(dict(path=p,sha256=sha(ROOT/p)))
 proposals=read(R/'PROPOSALS.json');bids=proposals['sources_hard']+proposals['sources_pilot']+proposals['sources_gate'];assert not old.intersection(bids),('BOOK_PRIOR_OVERLAP',old.intersection(bids))
 records=[fetch(b)for b in bids]
 write(R/'SOURCES.json',dict(books=records,audit=audit,old_book_ids=sorted(old),chosen_disjoint=True,scope='Allowed frozen934-951 source receipts, recursively inventoried by book fields. No948 live paths accessed; cannot claim disjointness from its prohibited unpublished sources.'))
 return records
if __name__=='__main__':runstage('stage2_sources',sources)
