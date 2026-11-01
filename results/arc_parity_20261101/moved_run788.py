print('788_MOVED_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter788 import *
import ctypes as C
def run():
 checkpoint('stage1_moved_before');assert(D/'MOVED_STRATA_BEFORE_DRAW.json').exists()
 cmd=['clang++','-std=c++17','-O2','-dynamiclib',str(D/'moved788.cpp'),'-o',str(G/'moved788.dylib')];r=subprocess.run(cmd,stdin=subprocess.PIPE,capture_output=True);assert r.returncode==0,r.stderr
 lib=C.CDLL(str(G/'moved788.dylib'));fn=lib.moved788;fn.argtypes=[C.c_int]*2+[C.c_void_p]*3+[C.c_uint64,C.c_int,C.c_void_p];fn.restype=C.c_int
 jobs=[dict(trial=788040000+i,index=i,A=27 if i%2==0 else 30,skip_dials=True)for i in range(128)];kk=keys(jobs,G/'moved/keys');out=defaultdict(list)
 for j in jobs:
  base=kk[j['trial']]['keys'];book=T.S.book_for(j['index'])['book']
  for a in ['I_ARC','I_SCAT','I_SB3L','K0_F1L']:
   k=makekey(a,base,j['trial']);auditkey(a,k);r=np.zeros((4,33,4),float);rr=np.asarray(k['read'],np.int32);S=np.asarray(k['S'],np.int32);act=np.asarray(k['actions'],np.int32)
   assert fn(j['A'],k['d'],rr.ctypes.data,S.ctypes.data,act.ctypes.data,788400000+j['index'],32,r.ctypes.data)==0
   out[a].append(dict(key_index=j['index'],book=book,language='en'if j['index']%2==0 else'fi',A=j['A'],draws=32,values=r.tolist()))
  heartbeat()
 compact={}
 for a,v in out.items():
  compact[a]={}
  for language in ['all','en','fi']:
   vv=[q for q in v if language=='all'or q['language']==language];avg=np.mean([q['values']for q in vv],axis=0)
   compact[a][language]=dict(draws=32*len(vv),books=sorted({q['book']for q in vv}),spacing={str(sp):[dict(d=d,moved=float(row[0]),tie_before_settling=float(row[1]),moved_after_settling=float(row[2]),tie_after_settling=float(row[3]),uniform_site_prediction=1-float(row[2])/83)for d,row in enumerate(avg[si])]for si,sp in enumerate([1,2,4,8])})
 p=G/'moved/draws.json';write(p,dict(rows=dict(out),source='uniform letters at fixed differing spacings; separate book strata cut before drawing'))
 tied={}
 for a in ['I_ARC','I_SB3L','K0_F1L']:
  tab=Counter()
  for slot in [0,1]:tab.update(read(PAST/f'TIED_BIN4_PART{slot}.json')['cells'][a])
  tied[a]={}
  for sp in [1,2,4,8]:
   pred=compact[a]['all']['spacing'][str(sp)];den=observed=before=after=0.
   for key,n in tab.items():
    scope,d,tie,what=key.split('/');d=int(d)
    if scope!='total'or tie!='1'or what!='opportunities':continue
    ret=tab.get(f'total/{d}/1/returns',0);den+=n;observed+=ret;before+=n*pred[min(d,32)]['tie_before_settling'];after+=n*pred[min(d,32)]['tie_after_settling']
   tied[a][str(sp)]=dict(opportunities=int(den),observed=observed/den,predicted_before_settling=before/den,predicted_after_settling=after/den,qualification='Diagnostic transport using only total-differing-letter bins; uniform letters and fixed spacing do not reproduce book-conditioned source clocks. Not a fitted target likelihood.')
 verdict={}
 for sp in [1,2,4,8]:
  vals={a:compact[a]['all']['spacing'][str(sp)][16]['moved_after_settling']for a in compact};verdict[str(sp)]=dict(moved_at16=vals,arc_below_scattered=vals['I_ARC']<vals['I_SCAT'],arc_below_anywhere=vals['I_ARC']<vals['I_SB3L'])
 write(D/'MOVED_SET.json',dict(groups=compact,mechanism_checks=verdict,tied_return_transport=tied,bulk=dict(path=str(p.relative_to(ROOT)),sha256=filehash(p)),K0A='NOT_BUILT: frozen RA12 law cap prevents4096 lawful draws; no substituted legal-key law.',caveat='Deck support size is invariant under a common right permutation. Its overlap with shifted read banks, pending-letter differences and book letter weights are also required to predict a return. Reduced simulation tests the proposed overlap mechanism; sufficiency requires fresh source-conditioned predictions.'))
 checkpoint('stage1_complete',draws_per_built_machine=4096)
if __name__=='__main__':run()
