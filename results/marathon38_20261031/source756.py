"""Unedited750 source components, task-required zero-site-equality boundary."""
from common756 import *
def strict_source(trial,nomap=False):
 B=S.S;book=B.books()[trial%9];A0=len(book['alphabet']);m=B.model(book);es=[]if nomap else C.ES
 groups,gi,neq=B.components(es);extra=[tuple(sorted((gi[OFF[i]+t],gi[OFF[j]+t])))for i,j,t in load(O/'SITES.json')['surviving']];assert all(a!=b for a,b in extra),'map forces a forbidden same-clock tie'
 neq=np.array(sorted(set(neq+extra)),np.int32);gp=np.array([gi[i]for i in range(sum(L))],np.int32);starts=np.array([OFF[i]for i in range(9)for _ in range(L[i])],np.int32);out=np.empty(sum(L),np.int32);lp=np.zeros(A0**4)if nomap else m['logp'];nocopy=np.empty((0,48),np.int32)
 seed0=int.from_bytes(hashlib.sha256(json.dumps([756000000,'strictR0',trial,nomap],separators=(',',':')).encode()).digest()[:8],'little')
 code=B.native().sample747(A0,sum(L),len(groups),lp.ctypes.data,gp.ctypes.data,starts.ctypes.data,neq.ctypes.data,len(neq),32,seed0,out.ctypes.data,nocopy.ctypes.data,0);assert code==0,code
 pt=[out[OFF[i]:OFF[i]+L[i]].tolist()for i in range(9)];assert all(pt[i][t]!=pt[j][t]for i,j,t in load(O/'SITES.json')['surviving']);assert B.audit(pt,es,[],0)
 plan=S.getplan('R0');return dict(status='PASS',trial=trial,pt=pt,source_hash=objsha(pt),s=0,realized_s=0,w='R0',runs=[],sites=[],plan_hash=objsha(plan),placement='SITES',variant='NO_TIES'if nomap else'FULL',kind='UNIFORM'if nomap else'GIBBS',redraws=0,book=dict(id=book['book'],book=book['book'],language=book['language']),language=book['language'],A=A0,diagnostics=B.diagnostics(pt,book),model_hash=m['hash'],strict_R0=True,source_inequalities=len(extra))
