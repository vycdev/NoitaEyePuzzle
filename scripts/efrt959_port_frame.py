"""Map-framed book windows with18 pairs, five classes, maximum class5."""
from efrt959_port_common import *
from efrt959_port_source import natural,Book,BOOKS
MAP_GROUPS=[([0,1,2],[28,31,34]),([0,1,2],[64,67,70]),([3,4,5,6,7],[28,31,34,37,40]),([3,8],[65,73]),([5,8],[78,39])]

def map_packet(bid,seed):
 src=natural(bid,seed);pt=src['plaintext'];rng=random.Random(seed+900000);bk=BOOKS[bid]
 passages=[];schedule=collections.defaultdict(list);pairs=[]
 for gi,(bodies,starts) in enumerate(MAP_GROUPS):
  text,win=bk.choose(34,True,rng,());passage=[ABC.index(c) for c in text];passages.append(dict(group=gi,**win))
  for b,s in zip(bodies,starts):schedule[b].append((s,passage,dict(group=gi,**win)))
  for i,b in enumerate(bodies):
   for j in range(i+1,len(bodies)):pairs.append([b,starts[i],bodies[j],starts[j],34])
 windows=[w for w in src['windows'] if w['target_start']<OPEN[w['body']]]
 for b in range(9):
  start=OPEN[b];prefix=pt[b][:start];new=prefix.copy();events=sorted(schedule[b]);events.append((L[b],[],None))
  for s,passage,win in events:
   n=s-len(new);assert n>=0,(b,s,len(new))
   if n:
    exclude=[]
    if len(new)==start:
     exclude=[ABC[pt[c][start]] for i,c,f in TREE if i==b and f==start]+[ABC[pt[c][start]] for c,j,f in TREE if j==b and f==start]
    text,w=bk.choose(n,s<L[b],rng,exclude)
    new.extend(ABC.index(c) for c in text);windows.append(dict(body=b,target_start=s-n,**w))
   if passage:new.extend(passage);windows.append(dict(body=b,target_start=s,**win))
  assert len(new)==L[b];pt[b]=new
 validate_framing(pt)
 for b,s,c,t,n in pairs:assert pt[b][s:s+n]==pt[c][t:t+n] and s!=t
 for w in windows:
  # Base prefix windows may be truncated by replacement; only validate their
  # retained prefix portion. Every NEW full window is literal book provenance.
  n=min(w['length'],OPEN[w['body']]-w['target_start']) if w['target_start']<OPEN[w['body']] else w['length']
  assert ''.join(ABC[v] for v in pt[w['body']][w['target_start']:w['target_start']+n])==bk.text[w['offset']:w['offset']+n]
 return dict(plaintext=pt,book=bid,source_seed=seed,windows=windows,passages=passages,pairs=pairs,framing='MAP_FRAMED_WORD_WINDOWS_18_PAIRS_MAX5',source_class_sizes=[3,3,5,2,2],verbatim_characters=1027,semantics='Concatenated word-aligned natural prose windows; all replacement seams included, not continuous prose.')
