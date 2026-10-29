"""Independent label-position scatter codec. Does not import producer codec."""
def inverse(gather):
 q=[0]*len(gather)
 for dst,src in enumerate(gather):q[src]=dst
 return q

def physical(k,seq,decode=True,trace=False):
 n=len(k['deck']);pos=inverse(k['deck']);ref=pos[:];A=[inverse(u) for u in k['actions']];S=inverse(k['S']);out=[];states=[];after=[]
 word=0;prev=-1;last=-8;face=-1;guards=handoffs=swaps=0
 sparse=k['id']=='WH8';baseline=k['id']=='TB3';sites8=sorted(k.get('restore_sites',[]))
 if sparse:assert sites8==sorted([p for p in k['guard_order'] if p in k['F']][:8]) and len(set(sites8))==8
 def deck(x):return inverse(x)
 for t,v in enumerate(seq):
  sites=k['read'][:]
  if face>=0 and pos[face] in sites:
   assert not baseline,'TB3 inactive guard violated'
   at=sites.index(pos[face]);sites[at]=next(p for p in k['guard_order'] if p not in sites and p!=pos[face]);guards+=1
  a=sites.index(pos[v]) if decode else v;c=pos.index(sites[a]);assert c!=face
  if trace:states.append(dict(t=t,a=a,c=c,sites=sites[:],deck=deck(pos),reference=deck(ref),wordlen=word,previousWord=prev,lastReset=last,lastFace=face))
  out.append(a if decode else c);pos=[A[a][p] for p in pos];ref=[S[p] for p in ref]
  this=[]
  if not baseline:
   if a==k['space']:
    if prev==k['parities'][0] and word%2==k['parities'][1] and t+1-last>=8:
     if sparse:
      for p in sites8:
       target=ref.index(p);q=pos[target]
       if q!=p:
        displaced=pos.index(p);pos[displaced]=q;pos[target]=p;this.append([p,q]);swaps+=1
      assert all(pos[ref.index(p)]==p for p in sites8)
     else:pos=ref[:]
     last=t+1;handoffs+=1
    prev=word%2;word=0
   else:word+=1
  if trace:after.append(dict(t=t,deck=deck(pos),reference=deck(ref),wordlen=word,previousWord=prev,lastReset=last,resets=handoffs,swaps=this))
  face=c
 return dict(out=out,guards=guards,handoffs=handoffs,restoration_swaps=swaps,states=states,after=after)
