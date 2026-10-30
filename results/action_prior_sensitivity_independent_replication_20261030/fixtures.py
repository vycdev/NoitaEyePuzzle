#!/usr/bin/env python3
import copy, hashlib, json, subprocess, sys
from pathlib import Path
from finalize import count,load,tables
import numpy as np
root=Path(__file__).resolve().parent; gen=root/'generated'; inputfile=gen/'dev.jsonl'
rows=[json.loads(x) for x in inputfile.read_text().splitlines()]
def seal(o): return {'o':o,'hash':hashlib.sha256(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()}
def save(path,arr): path.write_text(''.join(json.dumps(z,ensure_ascii=False,separators=(',',':'))+'\n' for z in arr))
fixtures={'all_equal':'1'*49,'exact':'1'*24+'0'*4+'1'*4+'0'*4+'1'*13,'broken':'1'*24+'0'*4+'1'*4+'0'*4+'1'*4+'0'+'1'*8,'predivergence13':'1'*37+'0'+'1'*11,'return13':'1'*24+'0'+'1'*13+'0'*11,'right_censored':'1'*24+'0'*25,'unequal_before_map_conflict':'1'*24+'0'+'1'*3+'0'+'1'*20}
expected={'all_equal':([1,0,0],0,0),'exact':([1,1,1],0,2),'broken':([0,0,0],0,3),'predivergence13':([1,0,0],0,1),'return13':([1,1,0],1,2),'right_censored':([0,0,0],1,1),'unequal_before_map_conflict':([1,1,0],0,2)}
for name,bits in fixtures.items():
 o=copy.deepcopy(rows[0]['o']);o['outputs'][0]=[[0]*49,[0 if v=='1' else 1 for v in bits]];z=rows.copy();z[0]=seal(o);p=gen/('fixture_'+name+'.jsonl');save(p,z);d,s,c,g=load(p,2);vals,r,cen,opp=count(bits);assert (vals,cen,opp)==expected[name],(name,vals,cen,opp);assert d[0,0,0,0].tolist()==vals
# Unchanged-arm bootstrap and exact known arithmetic are independently fixed.
d,s,c,g=load(inputfile,2);d[:,:,:,1,:]=d[:,:,:,0,:];tab,_=tables(d,s,c,g,378200000,20);assert all(v['change']==0 and v['bootstrap95']==[0,0] for v in tab['events'].values())
for typ in ('missing','duplicate','short','semantic'):
 z=copy.deepcopy(rows)
 if typ=='missing': z.pop()
 elif typ=='duplicate': z[-1]=z[0]
 elif typ=='short': z[0]['o']['outputs'][0][0].pop();z[0]=seal(z[0]['o'])
 else: z[0]['o']['outputs'][0][0][24]=(z[0]['o']['outputs'][0][0][24]+1)%83;z[0]=seal(z[0]['o'])
 p=gen/('mutation_'+typ+'.jsonl');save(p,z)
 if typ!='semantic':
  try: load(p,2);raise AssertionError('accepted '+typ)
  except ValueError: pass
 result=subprocess.run(['node',str(root/'export.cjs'),'verify','378000000','2',str(p)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 assert result.returncode!=0,typ
print(json.dumps({'mask_fixtures':list(fixtures),'identity_bootstrap':'pass','disk_mutations':['missing','duplicate','short','semantic-valid-hash'],'note':'synthetic masks are not physical examples'}))
