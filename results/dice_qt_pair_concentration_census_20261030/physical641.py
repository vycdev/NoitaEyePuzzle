def replay(q,reverse=False):
 k=q['key'];result=[]
 for seq in (q['S'] if reverse else q['pt']):
  out=[]
  if q['id']=='K0':
   deck=k['deck'][:]; last=None; spare=min(set(range(83))-set(k['read']))
   for v in seq:
    shown=deck[:]
    if last is not None and shown.index(last) in k['read']:
     j=shown.index(last);shown[j],shown[spare]=shown[spare],shown[j]
    if reverse:a=k['read'].index(shown.index(v));c=v;out.append(a)
    else:a=v;c=shown[k['read'][a]];out.append(c)
    assert c!=last
    deck=[deck[i] for i in k['actions'][a]];last=c
  else:
   deck=[k['D'][g['offset']+i] for g,start in zip(k['voices'],k['initial']) for i in g['mul'][start]]
   for v in seq:
    bank=[deck[i] for i in k['read_global']];assert len(set(bank))==k['A']
    if reverse:a=bank.index(v);out.append(a)
    else:a=v;out.append(bank[a])
    deck=[deck[i] for i in k['actions'][a]]
  result.append(out)
 return result
def verify(q):
 assert replay(q)==q['S'] and replay(q,True)==q['pt']
 if q['id']=='K0':
  k=q['key']
  for a,tape in enumerate(k['tapes']):
   p=list(range(83))
   for x,y in tape:p[x],p[y]=p[y],p[x]
   assert [k['S'][x] for x in p]==k['actions'][a]
 return sum(map(len,q['S']))
