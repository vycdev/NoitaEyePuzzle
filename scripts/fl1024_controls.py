"""Frozen complete-answer controls. A failed variant is dropped without repair."""
from fl1024_common import *
from fl1024_physical import encrypt,decode
from fl1024_oracle import oracle,sig

def parse(ip):
 z=Path(ip).read_text().split();N,A,B,base=map(int,z[:4]);ix=10;ds=[]
 for _ in range(4):n=int(z[ix]);ix+=1;ds.append(list(map(int,z[ix:ix+n])));ix+=n
 q=list(map(int,z[ix:ix+N]));ix+=N;ct=[];crib=[]
 for b in range(B):
  n,c=map(int,z[ix:ix+2]);ix+=2;ct.append(list(map(int,z[ix:ix+n])));ix+=n;crib.append(list(map(int,z[ix:ix+c])));ix+=c
 return dict(N=N,A=A,B=B,ct=ct,crib=crib,domains=ds,fixed=q,fault=int(z[7]),rt=int(z[9]))
def verify(hs,ip,A):
 p=parse(ip)
 if p['N']==83:
  for h in hs:
   assert encrypt('M61_A4',h['w'],h['q'],h['text'],A)==p['ct']
   assert decode('M61_A4',h['w'],h['q'],p['ct'],A)==h['text']
   assert all(a<0 or h['text'][b][t]==a for b,row in enumerate(p['crib'])for t,a in enumerate(row))
 return p['ct'],p['crib']
def copy_input(src,name,cap=10,fault=0):
 z=Path(src).read_text().split();z[4]=str(cap);z[7]=str(fault);ip=G/'inputs'/f'{name}.in';assert not ip.exists();ip.write_text(' '.join(z)+'\n');return ip

def main():
 clock('stage1_controls_start');table=G/'tables/reduced_A4.actions';shutil.copy2(OG/'tables/reduced_A4.actions',table);base={};inputs=[];tiny=[];build=read(R/'BUILD1024.json')
 write(R/'CONTROL_FREEZE1024.json',dict(build_sha256=sha(R/'BUILD1024.json'),variants=['L','S','LS'],test_rule='12complete tiny sets vs BASE/J and independent physical oracle;4English truths;20Finnish empty negatives; wrongreset/unsound prune must change sets; reversed language order must preserve complete tiny sets; drop without repair',pre_exposure_compiler_corrections=['emission set declaration moved before emit','literal reader cast to int to disambiguate std::bind'],gate_credit=False))
 buf=table.read_bytes();actions={(u,v,0,0):[list(buf[((u*2+v)*2+a)*6:((u*2+v)*2+a+1)*6])for a in range(2)]for u in range(2)for v in range(2)}
 for i in range(12):
  name=f'TINY{i:02}';ip=copy_input(OG/'inputs'/f'REL_TINY_{i:02}.in',f'C_{name}',cap=2)
  s,hs=execute(f'C_BASE_{name}',ip,A=2,table=table);ct,cr=verify(hs,ip,2);truth=oracle(ct,cr,actions);assert s['exhaustive']and{sig(h)for h in hs}==truth
  j,jh=execute(f'C_J_{name}',ip,variant='J',A=2,table=table);assert j['exhaustive']and{sig(h)for h in jh}==truth
  base[name]=truth;tiny.append(dict(i=i,keys=len(truth),set_sha256=digest(sorted(truth))));inputs.append((name,ip,2,table))
 old=read(OG/'GATE_A27_rows.json');truths=[s for s in old if s['hits']]
 jobs=read(ROOT/'results/finnish_relation_1022_20261104/generated/PILOT_JOBS1022.json')['negatives']
 for i,row in enumerate(truths):
  name=f'EN{i}';ip=copy_input(OG/'inputs'/f'{row["name"]}.in',f'C_{name}')
  s,hs=execute(f'C_J_{name}',ip,variant='J',A=27);verify(hs,ip,27);assert s['exhaustive']and hs
  base[name]={sig(h)for h in hs};inputs.append((name,ip,27,None))
 for i,job in enumerate(jobs):
  name=f'FI_NEG{i:02}';z=[83,30,9,30,10,10000,0,0,-1,28]
  for d in [list(range(30)),list(range(30)),[0],[0]]:z+=[len(d)]+d
  z+=[-1]*83
  for ct,k in zip(job['ct'],job['known']):z+=[len(ct),len(k)]+ct+k
  ip=G/'inputs'/f'C_{name}.in';ip.write_text(' '.join(map(str,z))+'\n');s,hs=execute(f'C_J_{name}',ip,variant='J',A=30);assert s['exhaustive']and not hs
  base[name]=set();inputs.append((name,ip,30,None))
 verdicts=[]
 for v in ['L','S','LS']:
  if v=='LS'and not all(x['passed']for x in verdicts):break
  checks=[];faults=[];failed=None
  try:
   for name,ip,A,tab in inputs:
    s,hs=execute(f'C_{v}_{name}',ip,variant=v,A=A,table=tab);verify(hs,ip,A);assert s['exhaustive']and{sig(h)for h in hs}==base[name],(name,'answer set/cap')
    checks.append(dict(name=name,keys=len(hs),exhaustive=True,nodes=s['nodes'],seconds=s['seconds']))
   for fault in [1,4]:
    caught=None
    for name,ip,A,tab in inputs[:12]:
     fp=copy_input(ip,f'C_{v}_FAULT{fault}_{name}',2,fault);s,hs=execute(f'C_{v}_FAULT{fault}_{name}',fp,variant=v,A=A,table=tab)
     if {sig(h)for h in hs}!=base[name]:caught=name;break
    assert caught is not None,('undetected fault',fault)
    faults.append(dict(fault=fault,passed=True,expected='changed set caught',case=caught))
   reversed_checks=[]
   for name,ip,A,tab in inputs[:12]:
    fp=copy_input(ip,f'C_{v}_FAULT5_{name}',2,5);s,hs=execute(f'C_{v}_FAULT5_{name}',fp,variant=v,A=A,table=tab);assert s['exhaustive']and{sig(h)for h in hs}==base[name]
    reversed_checks.append(name)
   faults.append(dict(fault=5,passed=True,expected='wrong language order stays complete',cases=reversed_checks))
  except Exception as e:failed=repr(e)
  verdicts.append(dict(variant=v,passed=failed is None,failure=failed,checks=checks,faults=faults,complete_sets=sum(x['name'].startswith('TINY')for x in checks),english_truths=sum(x['name'].startswith('EN')for x in checks),finnish_negatives=sum(x['name'].startswith('FI_NEG')for x in checks)))
  write(R/'CONTROLS1024.json',dict(variants=verdicts,tiny_oracles=tiny,surviving=[x['variant']for x in verdicts if x['passed']],no_post_exposure_repair=True));clock('stage1_variant_done',variant=v,passed=failed is None,failure=failed)
 clock('stage1_controls_done',surviving=[x['variant']for x in verdicts if x['passed']])
if __name__=='__main__':main()
