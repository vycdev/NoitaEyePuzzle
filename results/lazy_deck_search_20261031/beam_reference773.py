"""Independent Python beam using card positions, label dictionary, reader tests."""
def beam(pk,key,width=256):
 n=key['n'];inv=[]
 for u in key['actions']:
  v=[0]*n
  for x,y in enumerate(u):v[y]=x
  inv.append(v)
 states=[(tuple(range(n)),{},frozenset())];depth=0;nodes=0;pruned=False
 for b,row in enumerate(pk['ciphertext']):
  for t,label in enumerate(row):
   next_states=[]
   for pos,mapping,used in states:
    nodes+=1
    if t==0:pos=tuple(range(n))
    if label in mapping:
     card=mapping[label];letters=[j for j,r in enumerate(key['read']) if pos[card]==r]
    else:letters=[j for j,r in enumerate(key['read']) if pos.index(r) not in used]
    for j in letters:
     card=pos.index(key['read'][j]);pp=tuple(inv[j][site] for site in pos);mm={**mapping,label:card};uu=used|{card}
     if len(next_states)<width:next_states.append((pp,mm,uu))
     else:pruned=True
   if not next_states:return dict(DL=depth,nodes=nodes,capped=pruned)
   states=next_states;depth+=1
 return dict(DL=depth,nodes=nodes,capped=pruned)
