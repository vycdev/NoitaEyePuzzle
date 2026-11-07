"""Fresh public-window puzzle source with held keys and procedural seed replay.

LP development uses natural four-character windows with shared plaintext
opening/copy roots; it does not condition on ciphertext survival or a decoder.
All observed structure checks are reported rather than silently selecting keys.
"""
from lp1180_model import *
def source(seed,book,cfg):
 text=(G/f'books/PG{book}.txt').read_text()[:16000];rng=random.Random(seed);cc,neq=union_geometry();vals={};provenance=[];pt=[]
 # Compatible finite windows assigned to shared roots in chronological order.
 seams=[(b,t,min(4,n-t) if n-t>=8 else n-t) for b,n in enumerate(L) for t in range(0,n,4)]
 # Use the inherited non-overlapping4..7 partition exactly.
 seams=[]
 for b,n in enumerate(L):
  t=0
  while t<n:
   k=4 if n-t>=8 else n-t;seams.append((b,t,k));t+=k
 roots={r for row in cc for r in row};nb=collections.defaultdict(set)
 for a,b in neq:nb[a].add(b);nb[b].add(a)
 windows={n:list(dict.fromkeys(text[t:t+n] for t in range(len(text)-n+1))) for n in {k for _,_,k in seams}}
 off={n:{w:text.index(w) for w in windows[n]} for n in windows}
 def visit(i):
  if i==len(seams):return True
  b,t,n=seams[i];rr=cc[b][t:t+n];ws=windows[n].copy();rng.shuffle(ws)
  for w in ws:
   aa=[ABC.index(c) for c in w];local={};ok=True
   for r,a in zip(rr,aa):
    if r in vals and vals[r]!=a or r in local and local[r]!=a or any((vals.get(z,local.get(z))==a for z in nb[r])):ok=False;break
    local[r]=a
   if not ok:continue
   fresh=[r for r in local if r not in vals];vals.update(local);provenance.append(dict(book=book,body=b,start=t,length=n,offset=off[n][w]))
   if visit(i+1):return True
   provenance.pop()
   for r in fresh:del vals[r]
  return False
 assert visit(0),'finite source traversal exhausted';return [[vals[r] for r in row] for row in cc],provenance

def plant(cfg,seed,book,tag):
 key=draw(seed,cfg);sig=naming_draw(seed);pt,windows=source(seed,book,cfg);pp,ww=source(seed,book,cfg);assert pp==pt and ww==windows
 ct=encode(cfg,key,sig,pt);assert replay(cfg,key,sig,pt)==ct;c=collections.Counter(sum(ct,[]));N=sum(map(len,ct));metrics=dict(labels=len(c),doubles=sum(a==b for row in ct for a,b in zip(row,row[1:])),pearson=83/N*sum(v*v for v in c.values())-N,max_count=max(c.values()),forks=sum(next((t for t,(a,b) in enumerate(zip(ct[i],ct[j])) if a!=b),min(len(ct[i]),len(ct[j])))==f for i,j,f in TREE),mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK)
 a=dict(config=cfg,key=key,sigma=sig,plaintext=pt,ciphertext=ct,book=book,seed=seed,windows=windows,metrics=metrics,source='Unconditioned finite natural4..7windows and shared plaintext geometry; ciphertext structure reported, no key/source selection on decoder outcomes.')
 ap=G/f'answers/{tag}.json';ip=G/f'inputs/packet_{tag}.json';write(ap,a);write(ip,dict(ct=ct));return dict(answer=pin(ap),input=pin(ip),seed=seed,book=book,metrics=metrics,seed_replayed=True)
if __name__=='__main__':
 x=read(sys.argv[1]);write(sys.argv[2],plant(**x))
