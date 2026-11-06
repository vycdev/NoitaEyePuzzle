"""One native puzzle call. This process never opens a planted answer."""
from ls1101_common import *
from ls1101_geometry import input_plan,validate_input
from ls1101_physical import physical,legal
import argparse

def verify(p,key,pt):
 n,a=p['N'],p['A']
 if n==83:
  legal(key);assert physical(key,pt)==p['cipher']
 else:
  from ls1101_reduced import codec,layouts
  maps=[]
  for row in key['swaps']:
   mm=list(range(n))
   for x,y in row:mm[x]=y;mm[y]=x
   maps.extend(mm)
  assert (key['read'],maps) in layouts(n,a)
  assert codec(key['D'],key['read'],maps,source=pt)==p['cipher']
 assert all(v<0 or v==pt[b][t] for b,row in enumerate(p['crib']) for t,v in enumerate(row))
 flat=sum(pt,[]);assert all(len({flat[q] for q in g})==1 for g in input_plan(p))
 assert all(pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f] for i,j,f in p.get('tree',[]))
 assert key['read'][0]==p['cube']['origin']
 if p.get('affine_prior'):
  d=key['D'];aa=(d[1]-d[0])%n;bb=d[0];assert aa and all(c==(aa*q+bb)%n for q,c in enumerate(d))
 return True

def native_input(path,p,cap):
 n,a=p['N'],p['A'];fixed=p.get('fixed',{});I=[-1]*n;B=fixed.get('read',[-1]*a);M=[-1]*(a*n)
 if 'D' in fixed:
  for q,c in enumerate(fixed['D']):I[c]=q
 for q,c in fixed.get('D_partial',{}).items():I[c]=int(q)
 for j,v in fixed.get('read_partial',{}).items():B[int(j)]=v
 if 'swaps' in fixed:
  for aa,row in enumerate(fixed['swaps']):
   mm=list(range(n))
   for x,y in row:mm[x]=y;mm[y]=x
   M[aa*n:(aa+1)*n]=mm
 for aa,row in fixed.get('actions_partial',{}).items():M[int(aa)*n:(int(aa)+1)*n]=row
 full=all(v>=0 for row in p['crib'] for v in row) and n==83 and not p.get('force_latent_backend')
 if full:
  lines=[f'{cap} {p["solver_seed"]} {len(p["cipher"])} {p["cube"]["origin"]} {int(p.get("affine_prior",False))}', ' '.join(map(str,I)),' '.join(map(str,B)),' '.join(map(str,M))]
  for pt,ct in zip(p['crib'],p['cipher']):lines += [str(len(pt)),' '.join(map(str,pt)),' '.join(map(str,ct))]
  for field in ['passages','soft_passages']:
   hs=p.get(field,[]);lines.append(str(len(hs)));lines+=[' '.join(map(str,[h['i'],h['j'],h['start'],h['other_start'],h['length']])) for h in hs]
 else:
  groups=input_plan(p);lens=list(map(len,p['cipher']));off=[sum(lens[:i]) for i in range(len(lens))]
  par=list(range(sum(lens)))
  def find(x):
   while par[x]!=x:par[x]=par[par[x]];x=par[x]
   return x
  def join(x,y):
   x,y=find(x),find(y);par[max(x,y)]=min(x,y)
  for g in groups:
   for q in g:join(g[0],q)
  # Identical reset ciphertext prefixes determine the same decoded letters.
  shared={}
  for b,row in enumerate(p['cipher']):
   for t in range(len(row)):
    prefix=tuple(row[:t+1]);q=off[b]+t
    if prefix in shared:join(shared[prefix],q)
    else:shared[prefix]=q
  roots=sorted({find(q) for q in par});idx={r:i for i,r in enumerate(roots)};classes=[idx[find(q)] for q in range(len(par))]
  vals=[set() for r in roots]
  for q,v in enumerate(sum(p['crib'],[])):
   if v>=0:vals[classes[q]].add(v)
  named=[-2 if len(v)>1 else next(iter(v)) if v else -1 for v in vals]
  lines=[f'LATENT {n} {a} {p.get("K",3)} {cap} {p["solver_seed"]} {len(lens)} {p["cube"]["origin"]} {int(p.get("affine_prior",False))} {int(p.get("enumerate_classes",False))}', ' '.join(map(str,I)),' '.join(map(str,B)),' '.join(map(str,M)),str(len(roots)),' '.join(map(str,named))]
  for b,(pt,ct) in enumerate(zip(p['crib'],p['cipher'])):lines += [str(len(pt)),' '.join(map(str,pt)),' '.join(map(str,ct)),' '.join(map(str,classes[off[b]:off[b]+lens[b]]))]
  hs=p.get('passages',[]);lines.append(str(len(hs)));lines+=[' '.join(map(str,[h['i'],h['j'],h['start'],h['other_start'],h['length']])) for h in hs]
  neq=[(classes[off[i]+f],classes[off[j]+f]) for i,j,f in p.get('tree',[])];lines.append(str(len(neq)));lines+=[' '.join(map(str,v)) for v in neq]
 Path(path).write_text('\n'.join(lines)+'\n');return full

def solve(p,output,cap):
 tic=time.monotonic();validate_input(p,p['class_digest'])
 assert sha(G/'solver')==read(R/'BUILD1101.json')['binary']['sha256']
 os.environ['LS1101_CUT']='1' if p.get('support_cut',True) else '0'
 os.environ['LS1101_ARM']=p.get('arm','A')
 assert not p['cube']['path']
 flat=sum(p['crib'],[])
 if any(len({flat[q] for q in g if flat[q]>=0})>1 for g in input_plan(p)):return dict(status='UNSAT',seconds=time.monotonic()-tic,proof='conflicting named class')
 f=p.get('fixed',{})
 if p['N']==83 and all(k in f for k in ('read','D','swaps')):
  try:legal(f)
  except AssertionError:return dict(status='UNSAT',seconds=time.monotonic()-tic,proof='illegal fully supplied puzzle key')
 ip=Path(output).with_suffix('.native.txt');op=Path(output).with_suffix('.native.json');full=native_input(ip,p,max(.01,cap-.5))
 with Path(output).with_suffix('.native.log').open('w') as log:
  child=subprocess.Popen([str(G/('solver_mutant' if p.get('audit_mutant') else 'solver')),str(ip),str(op)],stdout=log,stderr=log)
  try:child.wait(timeout=cap)
  except subprocess.TimeoutExpired:
   child.terminate()
   try:child.wait(timeout=2)
   except subprocess.TimeoutExpired:child.kill();child.wait()
   return dict(status='UNKNOWN',external_cap=True,seconds=time.monotonic()-tic,backend='native')
 assert child.returncode==0,('NATIVE_ERROR',child.returncode)
 z=read(op);z['backend']='native_fulltext' if full else 'native_latent'
 if z['status']=='SOLVED':
  z['status']='SAT'
  if full:z['plaintext']=p['crib']
  verify(p,z['key'],z['plaintext'])
 elif z['status']=='UNKNOWN_CAP':z['status']='UNKNOWN'
 if p.get('enumerate_classes') and z['status']=='UNSAT':z['status']='ENUMERATED'
 return z

def main():
 ap=argparse.ArgumentParser();ap.add_argument('input',type=Path);ap.add_argument('output',type=Path);ap.add_argument('--cap',type=float,required=True);a=ap.parse_args();p=read(a.input)
 z=solve(p,a.output,a.cap);z['cube']=p['cube'];z['input_sha256']=sha(a.input);write(a.output,z)
if __name__=='__main__':main()
