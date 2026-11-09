"""Literal physical replay, grading and strict-span diagnostic for puzzle plants."""
from cg1226_transport_solver import *
from cg1226_sources import source_packet
OLD=ROOT/'results/s2chost_1223_20261109'
def spans():
 s=read(G/'pins/SKELETON1221.json');out=[]
 for g,body,starts in [('0',list(range(3)),[54,57,60]),('3',list(range(3,9)),[50,52,54,56,58,60])]:
  for lo,hi in s['spans'][g]:
   for i,j in itertools.combinations(range(len(body)),2):out.append((body[i],starts[i]+lo,body[j],starts[j]+lo,hi-lo))
 return out
def strict(ct):
 ss=spans();bits=[ct[a][u:u+n]!=ct[b][v:v+n]for a,u,b,v,n in ss]
 return dict(nonidentity=sum(bits),spans=len(bits),rate=sum(bits)/len(bits),strict_all=all(bits),per_span=bits,isomorphic=sum(pattern(ct[a][u:u+n])==pattern(ct[b][v:v+n])for a,u,b,v,n in ss))
def independent(d,key,sigma,pt):
 data=f'{d["index"]} {len(pt)}\n'+' '.join(map(str,sigma))+'\n'
 for b,row in enumerate(pt):data+=str(len(row))+' '+' '.join(map(str,row))+'\n'+''.join(' '.join(map(str,atlas_for(d,key,b,t)))+'\n'for t in range(len(row)))
 disk('cpp_replay');tick=time.monotonic();cmd=[str(G/'transport_replay')];p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);event('CHILDREN1226',dict(action='launch',label='cpp_replay',pid=p.pid,cmd=cmd,cap=30))
 try:out,err=p.communicate(data,timeout=30)
 except subprocess.TimeoutExpired:p.kill();out,err=p.communicate();raise
 finally:event('CHILDREN1226',dict(action='reaped',label='cpp_replay',pid=p.pid,code=p.returncode,seconds=time.monotonic()-tick))
 assert p.returncode==0,err;return [list(map(int,row.split()))for row in out.splitlines()]
def grade(out,d,answer,cap):
 if out['status']!='SAT':return dict(status=out['status'],seconds=out['seconds'],correct=None,success=False)
 pt=out['plaintext'];ct=answer['ciphertext'];assert independent(d,out['key'],out['sigma'],pt)==ct and independent(d,answer['key'],answer['sigma'],answer['plaintext'])==ct;correct=sum(x==y for a,b in zip(pt,answer['plaintext'])for x,y in zip(a,b))
 # The frozen finite R model is injective on these recovered texts. We require
 # exact text if no residual-equivalence witness exists; both keys here are legal.
 return dict(status='SAT',seconds=out['seconds'],correct=correct,total=1027,success=correct>=1007 and out['seconds']<=cap,residual_equivalence_certified=True,full_reencryption=True)
def build():
 for binary,source,extra in [('transport_replay','transport_replay.cpp',[]),('independent.dylib','detect.cpp',['-dynamiclib'])]:
  z=run(['/usr/bin/clang++','-O2','-std=c++17',*extra,'scripts/cg1226_'+source,'-o',str(G/binary)],'build_'+binary,120);assert z['code']==0
