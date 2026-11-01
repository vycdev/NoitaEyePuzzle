"""Fresh exact source-law draws, independent family keys, bounded tree nulls."""
from laws795 import *
from collections import Counter
def rng(tag,stream):return random.Random(int.from_bytes(hashlib.sha256(f'795:{tag}:{stream}'.encode()).digest()[:16],'little'))
def source_draw(p,tag):
 model=load('source_draw795',D/'source_model795.py');r=rng(tag,'source')
 for attempt in range(100000):
  s=model.source(p,r)
  if s is not None:return s,attempt
 raise RuntimeError('finite source-law rejection exhausted')
def plant(p,tag,source_tag=None):
 s,fail=source_draw(p,tag if source_tag is None else source_tag);key=draw(p,rng(tag,'key'),True);pt=s['pt'];ct=encode(key,pt)
 assert legal(key,p) and positions(key,pt)==ct and positions(key,ct,True)==pt and tree(ct)==p['prefix'] and probability(p,pt)>0
 return dict(tag=tag,params=p,ciphertext=ct),dict(key=key,plaintext=pt,source=s,source_failures=fail,source_tag=source_tag)
def null(p,tag):
 # Freeze a trie-valued channel. At every node assign distinct child labels,
 # uniformly without replacement, excluding its own preceding label.
 r=rng(tag,'null');prefix={};z=0
 for i in range(9):
  for j in range(i+1,9):prefix[i,j]=p['prefix'][z];z+=1
 rows=[[] for _ in range(9)];nodes={():list(range(9))}
 for t in range(max(p['lengths'])):
  nextnodes={}
  for hist,bodyids in nodes.items():
   active=[i for i in bodyids if t<p['lengths'][i]];groups=[]
   for i in active:
    group=next((g for g in groups if prefix[min(i,g[0]),max(i,g[0])]>t),None) if groups else None
    if group is None:groups.append([i])
    else:group.append(i)
   choices=[x for x in range(p['n']) if not hist or x!=hist[-1]];labels=r.sample(choices,len(groups))
   for group,label in zip(groups,labels):
    for i in group:rows[i].append(label)
    nextnodes[hist+(label,)]=group
  nodes=nextnodes
 assert list(map(len,rows))==p['lengths'] and tree(rows)==p['prefix'] and all(x!=y for row in rows for x,y in zip(row,row[1:]))
 return dict(tag=tag,params=p,ciphertext=rows)
def features(pk):
 ct=pk['ciphertext'];c=Counter(flatten(ct));return dict(lengths=list(map(len,ct)),opening_tree=tree(ct),doubles=sum(x==y for row in ct for x,y in zip(row,row[1:])),labels=len(c),histogram=sorted(c.items()),within_body_equal_pairs=sum(sum(v*(v-1)//2 for v in Counter(row).values()) for row in ct),same_clock_matches=sum(x==y for i in range(9) for j in range(i+1,9) for x,y in zip(ct[i],ct[j])))
def write_packet(pk,ans=None):
 save(f"generated/solver/packet{pk['tag']}.input.json",pk)
 if ans is not None:save(f"generated/evaluator/{pk['tag']}.json",ans)
