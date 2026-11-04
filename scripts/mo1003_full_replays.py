"""Supplemental nine-body1027-character physical controls; frozen engine unchanged."""
from mo1003_common import *
from mo1003_controls import extra
from mo1003_physical_a4 import encrypt as encrypt27
from mo1003_physical_a30 import encrypt as encrypt30
def main():
 clock('full_nine_body_verification_begin');rows=[];characters=0
 lengths=[98,102,117,101,136,123,118,119,113];off=list(itertools.accumulate([0]+lengths))[:-1]
 pairs=read(S981/'generated/answers/ladder2_0.json')['source']['pairs']
 groups=[(list(range(9)),2),([0,1,2],24),([3,4,5,6,7,8],5),([4,6,7,8],9),([6,7,8],20)]
 tree=[(b,c,max(n for ids,n in groups if b in ids and c in ids))for b in range(9)for c in range(b+1,9)]
 for A in [27,30]:
  for i in range(2):
   rng=random.Random(1003022000+100*A+i);parent=list(range(1027))
   def root(k):
    while parent[k]!=k:parent[k]=parent[parent[k]];k=parent[k]
    return k
   for b,c,n in tree:
    for j in range(n):parent[root(off[c]+j)]=root(off[b]+j)
   for b,s,c,t,n in pairs:
    for j in range(n):parent[root(off[c]+t+j)]=root(off[b]+s+j)
   neighbors=collections.defaultdict(set)
   for b,c,n in tree:
    x,y=root(off[b]+n),root(off[c]+n);assert x!=y;neighbors[x].add(y);neighbors[y].add(x)
   values={}
   for k in sorted({root(k)for k in range(1027)}):
    forbidden={values[j]for j in neighbors[k]if j in values};values[k]=rng.choice([a for a in range(A)if a not in forbidden])
   pt=[[values[root(o+j)]for j in range(n)]for o,n in zip(off,lengths)]
   assert all(pt[b][:n]==pt[c][:n]and pt[b][n]!=pt[c][n]for b,c,n in tree)
   assert all(pt[b][s:s+n]==pt[c][t:t+n]for b,s,c,t,n in pairs)
   word=[rng.randrange(A),rng.randrange(A),0,0];q=list(range(83));rng.shuffle(q)
   ct=encrypt27('M61_A4',word,q,pt)if A==27 else encrypt30('M61_A4',word,q,pt,A)
   p=dict(N=83,A=A,ct=ct,crib=pt,domains=[[v]for v in word]if i else[list(range(A)),list(range(A)),[0],[0]],fixed=q if i else[-1]*83,cap=30,limit=10000,enum=0)
   table=(S991 if A==27 else S993)/'generated/tables/M61_A4.actions'
   hs,s=call(f'full_whole_A{A}_{i}',p,G/'engine',table,extra=extra(6,37,34,pairs));assert s['exhaustive']and any(h['w']==word and h['text']==pt for h in hs)
   for h in hs:
    observed=encrypt27('M61_A4',h['w'],h['q'],h['text'])if A==27 else encrypt30('M61_A4',h['w'],h['q'],h['text'],A)
    assert observed==ct;characters+=1027
    if i:assert h['q']==q
   rows.append(dict(A=A,bodies=9,characters=1027,copy_pairs=18,opening_pairs=36,supplied_keyword_and_naming=bool(i),keys=len(hs),status=s['status']))
 write(R/'FULL_REPLAYS1003.json',dict(passed=True,post_pilot_verification=True,engine_unchanged=True,rows=rows,physical_characters=characters,seed_rule='1003022000+100A+i',source='Fresh anonymous synthetic letters on shared opening/copy classes; no corpus or Eye input.'))
 clock('full_nine_body_verification_complete',characters=characters)
if __name__=='__main__':main()
