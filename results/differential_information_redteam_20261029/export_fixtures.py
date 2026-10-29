import hashlib,json,os,subprocess
from pathlib import Path
O=Path(__file__).resolve().parent; G=O/'generated'; H=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/differential_rejoin_20261029')
s=(H/'tiny.cpp').read_text(); s=s[:s.index(' uint64_t prior=0;')]+''' ofstream f(dest);f<<N<<" "<<M<<" "<<typ<<"\\n";for(int j=0;j<N;j++)f<<(int)s[j]<<" ";f<<"\\n";for(auto &p:pairs){for(auto x:p.a)f<<x<<" ";for(auto x:p.b)f<<x<<" ";f<<p.target<<" "<<p.eqmask<<"\\n";}for(auto &u:truth.u){for(int j=0;j<N;j++)f<<(int)u[j]<<" ";f<<"\\n";} }\n'''
(G/'fixture_export.cpp').write_text(s)
env=os.environ.copy();env.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',MKL_NUM_THREADS='1')
subprocess.run(['clang++','-O2','-std=c++17',str(G/'fixture_export.cpp'),'-o',str(G/'fixture_export')],check=True,env=env)
cells=[(n,m,t) for m in [1,2] for n in [5,7,9,11,13] for t in [0,1]]+[(n,m,2) for n in [5,7] for m in [1,2]]
for i in [0,1,2,3,4,5,6,7,8,9,10,11,12,13,20,21]:
 n,m,t=cells[i]; trial=104210000+i; seed=int.from_bytes(hashlib.sha256(json.dumps([104000000,'tiny',trial,'key'],separators=(',',':')).encode()).digest()[:8],'big')
 subprocess.run([str(G/'fixture_export'),str(n),str(m),str(t),str(seed),'180','100000000','1',str(G/f'input_{i}.txt')],check=True,env=env)
