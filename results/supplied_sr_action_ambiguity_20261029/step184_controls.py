import json
from step184 import G, clock,save,inp,enc,sha
from step184_finish import parse,observations,ba
clock('nonmatching_controls_start');packets=inp();ids=json.loads((G.parent/'SELECTED.json').read_text());controls=[]
for i,(_,x) in enumerate(packets):
 for j,letter in enumerate(ids[i]['letters']):
  n,target,rows=parse(G/f'rows_{i}_{j}.txt');r=next((r for r in rows if not r['train']),None);assert r is not None
  k=x['key'];p=k['S'][:];trans=[r['pair']]+k['pairs'][letter][1:]
  for a,b in trans:p[a],p[b]=p[b],p[a]
  assert all(p[q]!=k['read'][letter] for q in k['read']) and p!=k['actions'][letter]
  acts=[a[:] for a in k['actions']];acts[letter]=p;out=enc(k,x['pt'],acts);obs=observations(x);bits=''.join(str(int(out[a][t]==out[b][t])) for a,b,t,_ in obs)
  assert bits[:n]!=target[:n] and (bits==target)==bool(r['all']) and (out==x['S'])==bool(r['C']) and bits[n:]==r['bits']
  controls.append(dict(packet=i,letter=letter,pair=r['pair'],action=p,transpositions=trans,train=False,all=bool(r['all']),C=bool(r['C']),return_sha256=sha(bits.encode()),ciphertext_sha256=sha(json.dumps(out,separators=(',',':')).encode()),test_balanced_accuracy=ba(list(map(int,target[n:])),list(map(int,bits[n:])))))
save('NONMATCHING_CONTROLS.json',controls);clock('nonmatching_controls_checkpoint')
