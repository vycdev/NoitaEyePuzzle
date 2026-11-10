"""Frozen numeric interface for exact synthetic card-puzzle discovery."""
from sc1255_model import *

def endpoint_equations(p):
 rs=readers(p['n'],p['a']);out=[]
 for t in range(max(map(len,p['crib']))):
  for b,(row,ct) in enumerate(zip(p['crib'],p['ciphertext'])):
   if t>=len(row):continue
   assert all(x is not None for x in row[:t+1]),'whole-text rung only'
   out.append((tuple(reversed(row[:t])),rs[row[t]],p['q'][ct[t]],b,t))
 return out

def replay(p,k):
 """Independent new endpoint replay, plus the reused full physical certifier."""
 for word,x,y,b,t in endpoint_equations(p):
  v=x
  for z in word:v=k['B'][k['T'][z][v]]
  assert v==y,(b,t,v,y)
 return verify(p,k)

def solve(p,B,seconds,tag,fixed=None,enumerate_all=False):
 start=time.monotonic();n=p['n'];a=p['a'];eq=endpoint_equations(p)
 ip=G/'inputs'/(tag+'.txt');op=G/'outputs'/(tag+'.native.json')
 assert not op.exists(),'Do not overwrite a retained solver output'
 fixed=fixed if fixed is not None else [[-1]*n for _ in range(a)]
 lines=[f'{n} {a} {p["s"]} {max(.01,seconds-2)} {int(enumerate_all)} {len(eq)}',' '.join(map(str,B if B is not None else [-1]*n))]
 lines+=[' '.join(map(str,row))for row in fixed]
 lines += [f'{len(w)} {x} {y} {b} {t}'+(' '+' '.join(map(str,w))if w else '')for w,x,y,b,t in eq]
 ip.write_text('\n'.join(lines)+'\n');log=G/'outputs'/(tag+'.log')
 with log.open('wb')as f:
  child=subprocess.Popen([str(G/'baseline1253'),str(ip),str(op)],stdout=f,stderr=subprocess.STDOUT)
  try:code=child.wait(timeout=max(.01,seconds-(time.monotonic()-start)))
  except subprocess.TimeoutExpired:
   child.kill();code=child.wait()
   return dict(status='FOREGROUND_CAP',seconds=time.monotonic()-start,valid=False,pid=child.pid,reaped=True,returncode=code)
 assert code==0,dict(returncode=code,log=log.read_text())
 r=read(op);keys=[dict(B=T[-1],T=T[:-1],q=p['q'])for T in r.pop('solutions')]
 for k in keys:assert replay(p,k)
 r.update(seconds_inclusive=time.monotonic()-start,valid=bool(keys),solution_count=len(keys),pid=child.pid,reaped=True,returncode=code)
 if enumerate_all:r['keys']=keys
 elif keys:r['key']=keys[0]
 return r

def compile_engine():
 clock('before_compile')
 subprocess.run(['clang++','-O3','-std=c++17','scripts/sc1255_baseline.cpp','-o',str(G/'baseline1253')],check=True)

if __name__=='__main__':compile_engine()
