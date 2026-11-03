"""Owned administrative context for unchanged step954 port equations."""
from efrt959_common import ROOT,R,G,START,read,write,sha,clock,charge,machine_seconds
import os,sys,collections,datetime,hashlib,json,math,random,re,time
for n in ['books','inputs','answers','outputs']:(G/n).mkdir(parents=True,exist_ok=True)
os.environ['CLANG_MODULE_CACHE_PATH']=str(G/'cache/clang')
used=machine_seconds
L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:i])for i in range(9)]
OPEN=[24,24,24,5,9,5,20,20,20];ABC='abcdefghijklmnopqrstuvwxyzäöå '
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5)for i in range(9)for j in range(i+1,9)]
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def flatten(x):return sum(x,[])
def split(x):return [list(x[o:o+n])for o,n in zip(OFF,L)]
def validate_framing(pt):
 assert list(map(len,pt))==L
 for i,j,f in TREE:assert pt[i][:f]==pt[j][:f]and pt[i][f]!=pt[j][f],(i,j,f)
 return dict(exact_pairwise_forks=36,lengths=L)
