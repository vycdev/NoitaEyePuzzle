print('776_PROPOSED_COMPARISON_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from native776 import *
from reduce776 import cp
clock('proposed_S_descriptive_before');pro=load(P/'PROTOCOL.json');out={}
for mi,m in enumerate(PRIMARY):
 out[m]={};folder=G/'main'/m;metadata=load(folder/'metadata.json');d=load(P/'MAIN_ALLOCATION.json')['primary_draws_per_key'][m]
 for maski,S in enumerate([[24,32],[20]]):
  a=np.load(folder/('MASK'+str(maski+1)+'.npy'));si=pro['menus'][maski].index(S);x=a[1::2,si,-1];h=int(x.sum());n=len(x)*d;rng=np.random.default_rng(776095000+mi*2+maski);bs=[]
  for z in range(40):bs.extend((x[rng.integers(0,len(x),(50,len(x)))].sum(axis=1)/n).tolist())
  ci=np.quantile(bs,[.025,.975]).tolist()if h else cp(0,n);out[m]['MASK'+str(maski+1)]=dict(S=S,hits=h,trials=n,keys=len(x),rate=h/n,cluster95=ci,plaintext_equalities_in_mask=len(pro['masks'][maski]['mask'])-len(S))
save('PROPOSED_S_COMPARISON.json',dict(status='LATE_DESCRIPTIVE',machines=out,scope='Fixed owner-proposed sparseS, reported alongside the frozen own-bestS primary result; no reselection, no label or weight.'))
clock('proposed_S_descriptive_checkpoint')
