"""Independent supplied-key state replay and protected-null constraints."""
from collections import Counter

def replay(q,decode=False,study='dice'):
 k=q['key'];out=[]
 for seq in q['S' if decode else 'pt']:
  if study=='dice' and q['id']!='K0':deck=[k['D'][g['offset']+i] for g,start in zip(k['voices'],k['initial']) for i in g['mul'][start]]
  else:deck=k['deck'][:]
  last=None;history=[];queue=[None]*k.get('d',0);res=[]
  for value in seq:
   if study=='dice' and q['id']!='K0':sites=k['read_global'][:]
   elif study=='dice':sites=k['read'][:]
   else:
    a=len(k['read']);kind=k['kind'];offset=0 if kind=='K0' else sum(history) if kind=='LF4' else sum(x+1 for x in queue if x is not None)
    sites=[k['read'][(offset-i if kind=='LF4' else offset+i)%a] for i in range(a)]
   if last is not None and ((study=='dice' and q['id']=='K0') or (study=='qt' and k['guard'])):
    pos=deck.index(last)
    if pos in sites:sites[sites.index(pos)]=min(set(range(83))-set(k['read'])) if study=='dice' else k['spare']
   token=sites.index(deck.index(value)) if decode else value
   symbol=value if decode else deck[sites[token]]
   res.append(token if decode else symbol)
   if study=='qt' and k['kind']=='QT':
    prior=queue.pop(0);queue.append(token);action=k['S'] if prior is None else k['actions'][prior]
   else:action=k['actions'][token]
   deck=[deck[i] for i in action]
   if study=='qt' and k['kind']=='LF4':history=(history+[token])[-3:]
   last=symbol
  out.append(res)
 return out

def verify(q,study):
 assert replay(q,False,study)==q['S'];assert replay(q,True,study)==q['pt']
 assert all(a!=b for body in q['S'] for a,b in zip(body,body[1:]))
 if study=='dice' and q['id']=='K0':
  k=q['key']
  for idx,tape in enumerate(k['tapes']):
   p=list(range(83))
   for i,j in tape:p[i],p[j]=p[j],p[i]
   assert [k['S'][x] for x in p]==k['actions'][idx]

def null(q,parent):
 r=q['null_receipt'];p=r['P'];assert sorted(p)==list(range(83));assert r['proposals']==2048 and len(r['attempts'])==9 and all(1<=x<=100000 for x in r['attempts'])
 for i,(a,b) in enumerate(zip(parent['S'],q['S'])):
  assert Counter(a)==Counter(b) and all(x!=y for x,y in zip(b,b[1:]))
  opening=max(next((j for j,(x,y) in enumerate(zip(a,c)) if x!=y),min(len(a),len(c))) for z,c in enumerate(parent['S']) if z!=i)
  assert a[:opening+1]==b[:opening+1]
 for h in parent['H']:
  for i,j in ((h['i'],h['start']),(h['j'],h['other_start'])):
   assert q['S'][i][j:j+h['length']]==[p[x] for x in parent['S'][i][j:j+h['length']]]
