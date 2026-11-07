"""Make a compact exact replay recipe for already-exposed public synthetic cases."""
from rt1171_model import *

def main():
 reservations=read(ROOT/'results/tcpath_1168_20261107/RESERVATIONS1168.json');books={b['book']:b for b in reservations['books']};out=[]
 for i in range(2):
  old=read(ROOT/f'generated/tp1168/answers/pilot{i}.json');src=old['source'];bid=src['book'];text=(ROOT/f'generated/tp1168/books/A27_{bid}.txt').read_text();sha=hashlib.sha256(text.encode()).hexdigest()
  assert sha in (books[bid]['normalized_sha256'],books[bid]['collapsed_sha256'])
  pt=[[-1]*n for n in L]
  for w in src['windows']:
   frag=text[w['offset']:w['offset']+w['length']];pt[w['body']][w['start']:w['start']+w['length']]=[ABC.index(c)for c in frag]
  changes=[]
  for b,row in enumerate(src['plaintext']):
   for j,v in enumerate(row):
    if pt[b][j]!=v:changes.append([b,j,v]);pt[b][j]=v
  assert pt==src['plaintext'];key=dict(tapes=[tape(t)for t in old['key']['T']],q=old['key']['q']);req=read(G/f'inputs/development{i}.json');assert encrypt(pt,key['tapes'],key['q'])==req['ciphertext']
  out.append(dict(seed=1168100000+i,book=books[bid],normalized_replay_sha256=sha,windows=src['windows'],exposed_corrections=changes,key=key,input_pin=pin(G/f'inputs/development{i}.json')))
 reduced=[]
 for i in range(6):
  req=read(ROOT/f'generated/tc2_1165/inputs/E1_control{i}_120.json');reduced.append({k:v for k,v in req.items()if k in('n','a','crib','ciphertext','enumerate_all')})
 faults=[]
 for i in range(3):
  req=read(ROOT/f'generated/tc2_1165/inputs/E1_fault{i}_120.json');req={k:v for k,v in req.items()if k in('n','a','crib','ciphertext')};req['disabled']=i==2;faults.append(req)
 write(R/'EXPOSED_REPLAY_RECIPE1171.json',dict(scope='Public already-exposed synthetic inputs only; no fresh plant or Eye payload',alphabet=ABC,lengths=L,plants=out,reduced_packets=reduced,fault_packets=faults))
 print('recipe',[(r['seed'],len(r['windows']),len(r['exposed_corrections']))for r in out])
if __name__=='__main__':main()
