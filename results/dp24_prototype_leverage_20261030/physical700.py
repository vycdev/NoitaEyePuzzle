"""Position-based encode/decode and protected-null verification."""
from collections import Counter

def run(q,decode=False):
 k=q['key']; is_k=q['id']=='K0'; outputs=[]
 for inp in q['S' if decode else 'pt']:
  if is_k: deck=k['deck'][:]; readers=k['read'];spare=next(x for x in range(83) if x not in readers)
  else:
   deck=[k['D'][voice['offset']+j] for voice,state in zip(k['voices'],k['initial']) for j in voice['mul'][state]];readers=k['read_global']
  last=None;out=[]
  for x in inp:
   visible=deck[:]
   if is_k and last is not None:
    p=visible.index(last)
    if p in readers:visible[p],visible[spare]=visible[spare],visible[p]
   bank=[visible[p] for p in readers]
   letter=bank.index(x) if decode else x
   cipher=x if decode else bank[letter]
   out.append(letter if decode else cipher)
   deck=[deck[pos] for pos in k['actions'][letter]];last=cipher
  outputs.append(out)
 return outputs

def verify_original(q):
 assert run(q)==q['S'] and run(q,True)==q['pt'];return sum(map(len,q['pt']))
def verify_null(parent,q):
 receipt=q['null_receipt'];perm=receipt['P'];assert sorted(perm)==list(range(83)) and receipt['proposals']==2048
 assert len(receipt['attempts'])==9 and all(0<n<=100000 for n in receipt['attempts'])
 for i,(a,b) in enumerate(zip(parent['S'],q['S'])):
  assert len(a)==len(b) and Counter(a)==Counter(b) and all(x!=y for x,y in zip(b,b[1:]))
  prefix=0
  for j,c in enumerate(parent['S']):
   if j==i:continue
   n=0
   while n<min(len(a),len(c)) and a[n]==c[n]:n+=1
   prefix=max(prefix,n)
  assert a[:prefix+1]==b[:prefix+1]
 for h in parent['H']:
  for body,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
   for t in range(start,start+h['length']):assert q['S'][body][t]==perm[parent['S'][body][t]]
