from m67_974_common import *
import m67_974_models as M
import m67_974_search as S
LIB=None
def batch(m,bodies,seconds=90,wl=None,n=83,A=27,W=27):
 global LIB
 if LIB is None:
  LIB=C.CDLL(str(G/'depth.dylib'));LIB.batchdepth974.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_double,C.c_void_p,C.c_void_p]
 wl=M.words()if wl is None else wl;assert 1<=len(bodies)<=63 and len(set(map(len,bodies)))==1;t=time.monotonic();d=S.data(m,wl,n,A,W);depth=S.arr([0]*len(bodies));stats=S.arr([0]*4,C.c_uint64)
 LIB.batchdepth974(S.arr(flatten(bodies)),len(bodies),len(bodies[0]),n,A,W,d['trie'],d['motion'],seconds,depth,stats);elapsed=time.monotonic()-t;charge('batch_depth_'+m,elapsed)
 if not stats[2]:assert stats[1]==len(wl)*W**4
 return dict(depths=list(depth),nodes=int(stats[0]),covered=int(stats[1]),domain=len(wl)*W**4,status='UNKNOWN'if stats[2]else'EXHAUSTIVE',common_prefix=int(stats[3]),seconds=elapsed)
def check():
 clock('stage2_depth_before');t=time.monotonic();subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib','scripts/m67_974_depth.cpp','-o',str(G/'depth.dylib')],check=True);charge('depth_build',time.monotonic()-t);rows=[]
 wl=['alpha','alpine','beta','betas','delta','deltas','gamma','gamut','kirja','kirjoitus','sana','sanasto'];n=11;A=W=3
 for j,m in enumerate(M.IDS):
  rng=random.Random(974130000+j);p=[[rng.randrange(A)for _ in range(19)]for i in range(3)];k=M.drawkey(974140000+j,len(wl),W);ct=M.encode(m,k,p,wl,n,A);packets=[ct[0],ct[0][:5]+ct[1][5:],ct[0][:5]+ct[2][5:]];expected=[]
  for row in packets:
   b=S.census(m,[row],wl,n,A,W,brute=True);expected.append(b['depths'][0])
  for bodies,exp in [(packets,expected),(packets*7,expected*7)]:
   o=batch(m,bodies,wl=wl,n=n,A=A,W=W);assert o['status']=='EXHAUSTIVE'and o['depths']==exp;rows.append(dict(machine=m,packets=len(bodies),expected=exp,observed=o['depths'],agree=True))
 write(R/'DEPTH_CONTROL.json',dict(rows=rows,all_agree=True,before_pilot=True,source_sha256=sha(ROOT/'scripts/m67_974_depth.cpp'),wrapper_sha256=sha(Path(__file__)),binary_sha256=sha(G/'depth.dylib')));clock('stage2_depth_checkpoint',cases=len(rows))
if __name__=='__main__':stage('stage2_depth',check)
