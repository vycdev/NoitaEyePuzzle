"""Cheap necessary-bound/witness pass over every census string, before slow calls."""
from fs1182_solver import *
worker=int(sys.argv[1]);rows=[]
for n in NAMES:
 for mode in ('iid','opening'):
  for i in range(8):
   if (NAMES.index(n)*16+(mode=='opening')*8+i)%2!=worker:continue
   seed=1182630000+1000*NAMES.index(n)+(100 if mode=='opening' else 0)+i;ct=random_packet(seed,mode=='opening');tag=f'census_{n}_{mode}_{i}';packet=G/f'inputs/{tag}_packet.json';write(packet,dict(ciphertext=ct,seed=seed,mode=mode));spec=model_spec(n,ct);rr=native(spec,.05,tag+'_prepass')
   out=G/f'outputs/{tag}_prepass.json';write(out,rr)
   rows.append(dict(name=n,mode=mode,index=i,seed=seed,packet=pin(packet),result=pin(out),status=rr['status'],seconds=rr['seconds'],prepass_cap=.05))
write(G/f'outputs/census_prepass_{worker}.json',rows)
