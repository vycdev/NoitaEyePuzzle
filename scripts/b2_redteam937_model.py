"""Independent Python B2 physical model; stdlib only, no production imports."""
def physical(packet,key,decode=False):
 w=key['w'];readers=[83*a//27 for a in range(27)];lookup={p:a for a,p in enumerate(readers)}
 supports=[readers[:14],[p for p in range(83) if p not in lookup][:13]]
 pairs=[]
 for a in range(27):
  pairs.append([])
  for support in supports:
   n=len(support);used=set()
   for j in range(n):
    x=(w[(a+1)%6]+j)%n;y=(a+w[a%6]-x)%n
    if x==y or x in used or y in used:continue
    pairs[-1].append((support[x],support[y]));used.update((x,y))
    if len(used)==6:break
 route=[p for j in sorted(range(6),key=lambda j:(w[j],j)) for p in range(j,83,6)]
 initial=[(key['mul']*p+key['off'])%83 for p in route];out=[]
 for body in packet:
  deck=initial[:];text=[];render=[]
  for t,v in enumerate(body):
   shift=sum(a+1 for a in text[-3:])
   if decode:
    site=deck.index(v)
    if site not in lookup:return None
    a=(lookup[site]-shift)%27;render.append(a)
   else:a=v;render.append(deck[readers[(a+shift)%27]])
   deck=deck[1:]+deck[:1]
   if t>=3:
    for p,q in pairs[text[t-3]]:deck[p],deck[q]=deck[q],deck[p]
   text.append(a)
  out.append(render)
 return out
