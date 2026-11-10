"""Replay and first-hit membership audit after the two pilot outputs are sealed."""
from sf1253_run import *

def canonical(fixed):
 out=[]
 for row in fixed:
  used={v:i for i,v in enumerate(row)if v>=0};c=row[:]
  for x,v in enumerate(row):
   if v>=0:continue
   root=x
   while root in used:root=used[root]
   c[x]=root
  assert sorted(c)==list(range(len(row)));out.append(c)
 return out

def guided(p,k):
 """Follow a supplied legal witness through exactly the first-divergence partition.

 This post-answer diagnostic checks branch membership and is not a recovery run.
 """
 n=p['n'];a=p['a'];fixed=[[-1]*n for _ in range(a)];eq=endpoint_equations(p);discoveries=[]
 for iteration in range(n*a+1):
  c=canonical(fixed);bad=None
  for index,(w,x,y,b,t)in enumerate(eq):
   v=x
   for z in w:v=k['B'][c[z][v]]
   if v!=y:bad=(index,w,x,y,b,t);break
  if bad is None:return dict(discoveries=len(discoveries),trace=discoveries,all_endpoints_pass=True,supplied_witness_only=True)
  index,w,x,y,b,t=bad;v=x;seen=set();found=False
  for z in w:
   cell=(z,v)
   if fixed[z][v]<0 and cell not in seen:
    seen.add(cell)
    if k['T'][z][v]!=c[z][v]:
     true=k['T'][z][v];fixed[z][v]=true
     moved={i for i,value in enumerate(fixed[z])if value>=0 and i!=value}|{value for i,value in enumerate(fixed[z])if value>=0 and i!=value}
     assert len(moved)<=p['s'];assert all(fixed[z][i]!=i for i in moved)
     discoveries.append(dict(equation=index,body=b,t=t,letter=z,row=v,value=true,earlier_rows_fixed=sum(value>=0 for row in fixed for value in row)));found=True;break
    fixed[z][v]=c[z][v]
   v=k['B'][c[z][v]]
  assert found,'LEGAL_WITNESS_MISSING_FROM_FIRST_HIT_BRANCHES'
 raise AssertionError('GUIDED_PATH_DID_NOT_TERMINATE')

def main():
 clock('post_seal_audit');seal=read(R/'SEAL_B_s2_pilot.json');inputs=read(R/'INPUTS_B_s2_pilot.json');freeze=read(R/'FREEZE1253.json');pins=[]
 for r in freeze['code']+[freeze['binary']]:assert pin(ROOT/r['path'])==r;pins.append(r['path'])
 # Exact source/model function reuse, with changed task-local bookkeeping only.
 names={'inv','readers','moves','keygen','encode','physical','decode','schema','source','plant','verify','equations','probes','matched_null'}
 original=ast.parse((ROOT/'scripts/sb1250_model.py').read_text());new=ast.parse((ROOT/'scripts/sf1253_model.py').read_text())
 od={x.name:ast.dump(x,include_attributes=False)for x in original.body if isinstance(x,ast.FunctionDef)and x.name in names}
 nd={x.name:ast.dump(x,include_attributes=False)for x in new.body if isinstance(x,ast.FunctionDef)and x.name in names}
 # source() changes only the task-owned SOURCES receipt name.
 assert set(od)==names and all(od[k].replace('SOURCES1250','SOURCES1253')==nd[k]for k in names)
 rows=[]
 for j,record in zip(inputs['jobs'],seal['outputs']):
  assert pin(ROOT/record['output']['path'])==record['output'];assert pin(ROOT/j['input']['path'])==j['input'];assert pin(ROOT/j['answer']['path'])==j['answer']
  p,a=plant(j['language'],j['seed'],j['s']);stored=read(ROOT/j['input']['path']);answer=read(ROOT/j['answer']['path']);assert stored==dict(packet=p,B=a['key']['B']);assert answer==a;assert replay(p,a['key'])
  rows.append(dict(tag=j['tag'],input_reproduced=True,answer_reproduced=True,guided=guided(p,a['key'])))
 historical=[]
 for r in read(R/'PINS1253.json')['pins']:
  assert pin(ROOT/r['local']['path'])==r['local'];assert sha((ROOT/r['original']).read_bytes())==r['local']['sha256'];historical.append(r['original'])
 dump('AUDIT1253',dict(utc=utc(),pilot_reproduction=rows,frozen_files_unchanged=pins,reused_functions=sorted(names),historical_pins_unchanged=historical,scope='Input/hash reproduction and supplied-witness membership only; no search or regrading.'))
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and'/cache/'not in str(p)]
 dump('BULK_MANIFEST1253',dict(utc=utc(),files=files,total_bytes=sum(x['bytes']for x in files),regeneration='python -B scripts/sf1253_reproduce.py --fetch-sources restores the four exact public source bodies and pinned schemas, then reproduces pilot input/answer hashes without search or reading answer files. In a fresh task output directory: python -B scripts/sf1253_controls.py; python -B scripts/sf1253_campaign.py freeze; python -B scripts/sf1253_campaign.py. Retained solver/campaign outputs cannot be overwritten. For existing sealed files: python -B scripts/sf1253_audit.py independently checks branch membership and implementation pins.',dependencies='Python3.12 standard library; clang++ C++17; single-thread native search; no package installation.'))
 clock('post_seal_audit_complete')

if __name__=='__main__':main()
