"""Complete tiny answer-set comparisons and supplied-key physical controls."""
from bx1005_common import *
from bx1005_physical_cl import encrypt as encrypt_cl,physical_actions
from bx1005_physical_a30 import encrypt as encrypt_full

def signature(rows):return {(tuple(x['w']),tuple(x['q']),tuple(map(tuple,x['text'])))for x in rows}
def tied(h,pairs):return all(h['text'][b][s:s+n]==h['text'][c][t:t+n]for b,s,c,t,n in pairs)
def verify(rows,p,model='CL',pairs=()):
 for h in rows:
  actual=encrypt_cl(h['text'],h['w'],h['q'],p['N'],p['A'])if model=='CL'else encrypt_full(model,h['w'],h['q'],h['text'],p['A'])
  assert actual==p['ct'];assert all(t[:len(cr)]==cr for t,cr in zip(h['text'],p['crib']));assert tied(h,pairs)
  assert all(v<0 or h['q'][y]==v for y,v in enumerate(p['fixed']))
 return sum(sum(map(len,h['text']))for h in rows)
def bridge_extra(anchor,start,n,pairs,meet,sparse=()):return extra(anchor,start,n,pairs)+[meet,len(sparse),*[v for x in sparse for v in x]]
def main():
 clock('stage2_controls_begin');tiny=[];characters=0;witnesses=0;faults=[]
 for i in range(12):
  rng=random.Random(1005020000+i);N=7;A=2;w=[rng.randrange(A)for _ in range(4)];q=list(range(N));rng.shuffle(q)
  pt=[[rng.randrange(A)for _ in range(n)]for n in [8,9,10]];pt[1][3:6]=pt[0][2:5];pairs=[[0,2,1,3,3]]
  ct=encrypt_cl(pt,w,q,N,A);p=dict(N=N,A=A,ct=ct,crib=[r[:i%4]for r in pt],domains=[list(range(A))for _ in range(4)],fixed=[-1]*N,cap=30,limit=1000000,enum=1)
  ref,rs=call(f'control{i}_981',p,G/'reference');assert rs['exhaustive']
  middle,ms=call(f'control{i}_1003',p,G/'middle','-',extra=extra(0,2,3,pairs));assert ms['exhaustive']
  bf,fs=call(f'control{i}_bridge_free',p,G/'bridge','-',extra=bridge_extra(0,2,3,[],i%3));assert fs['exhaustive']and signature(bf)==signature(ref)and len(bf)==len(signature(bf))
  bt,ts=call(f'control{i}_bridge_tied',p,G/'bridge','-',extra=bridge_extra(0,2,3,pairs,i%3));expected=[h for h in ref if tied(h,pairs)]
  assert ts['exhaustive']and signature(bt)==signature(middle)==signature(expected)and len(bt)==len(signature(bt))
  for hs in [ref,middle,bf,bt]:characters+=verify(hs,p);witnesses+=len(hs)
  tiny.append(dict(case=i,meet=i%3,nominal_keys=16*math.factorial(7),reference=len(ref),middle=len(middle),bridge_free=len(bf),bridge_tied=len(bt),set_sha256=hashlib.sha256(repr(sorted(signature(bt))).encode()).hexdigest()))
  if i==0:
   assert bt
   spill,ss=call('control_forced_disk',p,G/'bridge','-',extra=bridge_extra(0,2,3,pairs,0),bridge_memory=1);assert ss['spills']>0 and ss['exhaustive']and signature(spill)==signature(bt);characters+=verify(spill,p);witnesses+=len(spill)
   drop=bt[0]['w'][0];bad=dict(p,domains=[[x for x in p['domains'][0]if x!=drop],*p['domains'][1:]])
   bh,bs=call('fault_drop_keyword',bad,G/'bridge','-',extra=bridge_extra(0,2,3,pairs,0));assert bs['exhaustive']and signature(bh)=={h for h in signature(bt)if h[0][0]!=drop}and signature(bh)!=signature(bt)
   faults.append(dict(name='dropped_keyword',caught=True));characters+=verify(bh,bad);witnesses+=len(bh)
   mutant=bt[0]['q'][:];mutant[0]=mutant[1]
   try:encrypt_cl(bt[0]['text'],bt[0]['w'],mutant,N,A)
   except AssertionError:faults.append(dict(name='nonbijective_naming',caught=True))
   else:raise AssertionError('NONBIJECTION_FAULT_ESCAPED')
   pos=q[:];moves=physical_actions(N,A,w);broken=[]
   for text in pt:
    row=[]
    for a in text:row.append(pos.index(3*a));pos=[moves[a][site]for site in pos]
    broken.append(row)
   assert broken!=ct;faults.append(dict(name='omitted_reset',caught=True))
 # Four actual nine-body plants with complete supplied key and exact geometry.
 whole=[];lengths=[98,102,117,101,136,123,118,119,113];off=list(itertools.accumulate([0]+lengths))[:-1]
 pairs=read(S981/'generated/answers/ladder2_0.json')['source']['pairs']
 groups=[(list(range(9)),2),([0,1,2],24),([3,4,5,6,7,8],5),([4,6,7,8],9),([6,7,8],20)]
 tree=[(b,c,max(n for ids,n in groups if b in ids and c in ids))for b in range(9)for c in range(b+1,9)]
 for A in [27,30]:
  for i in range(2):
   rng=random.Random(1005021000+100*A+i);parent=list(range(1027))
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
   for k in sorted({root(k)for k in range(1027)}):values[k]=rng.choice([a for a in range(A)if a not in {values[j]for j in neighbors[k]if j in values}])
   pt=[[values[root(o+j)]for j in range(n)]for o,n in zip(off,lengths)]
   w=[rng.randrange(A),rng.randrange(A),0,0];q=list(range(83));rng.shuffle(q);ct=encrypt_full('M61_A4',w,q,pt,A)
   p=dict(N=83,A=A,ct=ct,crib=pt,domains=[[v]for v in w],fixed=q,cap=30,limit=10000,enum=0)
   table=(S991 if A==27 else S993)/'generated/tables/M61_A4.actions'
   hs,s=call(f'whole_A{A}_{i}',p,G/'bridge',table,extra=bridge_extra(6,37,34,pairs,28));assert s['exhaustive']and len(hs)==1 and hs[0]['q']==q and hs[0]['text']==pt
   characters+=verify(hs,p,'M61_A4',pairs);witnesses+=len(hs)
   whole.append(dict(A=A,case=i,status=s['status'],characters=1027,copies=18,opening_pairs=36,joins=s['joins']))
 write(R/'CONTROLS1005.json',dict(passed=True,reduced_complete_set_comparisons=12,nominal_keys=12*16*math.factorial(7),tiny=tiny,whole=whole,faults=faults,forced_disk_join_passed=True,physical_witnesses=witnesses,physical_characters=characters))
 clock('stage2_controls_complete',witnesses=witnesses,characters=characters)
if __name__=='__main__':main()
