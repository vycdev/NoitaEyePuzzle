from common872 import *
from source872 import generate,validate,books,direct_language
from codec872 import make_key,encode
from decoder872 import decode
from decoder_k0_872 import decode as decode_k0
from metrics872 import measure
from stage1_872 import source_transport
import numpy as np
import subprocess

def k0keys(tag,jobs):
 folder=G/tag;folder.mkdir(exist_ok=True);write(folder/'jobs.json',[dict(trial=t,index=i,A=27 if i%2==0 else 30,support_only=True)for t,i in jobs])
 with(folder/'node.log').open('w')as f:
  subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'keys872.cjs'),str(folder/'jobs.json'),str(folder/'keys.jsonl'),str(folder/'pins.json')],stdout=f,stderr=subprocess.STDOUT,check=True,env=os.environ.copy(),timeout=1200)
 return {x['trial']:x['keys']['K0P']for x in map(json.loads,(folder/'keys.jsonl').open())}

def enc_k0(pt,k):
 deck=k['deck'][:];out=[];last=None
 for a in pt:
  if last is not None and deck.index(last)in k['read']:
   p=deck.index(last);q=k['spare'];deck[p],deck[q]=deck[q],deck[p]
  face=deck[k['read'][a]];out.append(face);deck=[deck[p]for p in k['actions'][a]];last=face
 return out

def text_packet(s,k,machine):
 validate(s['pt'])
 if machine=='I_ARC':
  S=[encode(p,k)for p in s['pt']];assert [decode(c,k)for c in S]==s['pt']
 else:
  S=[enc_k0(p,k)for p in s['pt']];assert [decode_k0(c,k)[0]for c in S]==s['pt']
 assert all(a!=b for row in S for a,b in zip(row,row[1:]))
 return S

def enrich(r,S):
 b=r['bins'];ss=r['component_sizes'];nf=not r['doubles']and 45<=r['S2']<=95 and b[0]<=6 and b[1]>=8 and 327<=r['R']<=399 and 100<=r['J']<=122
 mf=r['M']>=12 and r['closures_m']>=7 and r['noncommuting']>=119 and r['triangle_agreements']>=25 and not r['triangle_failures']
 raw=r['passages']>=18 and r['passages']-5>=13 and r['closures']>=69 and r['noncommuting']>=119 and r['triangle_agreements']>=25 and not r['triangle_failures']
 # extras counts alignments outside the five known maximal base windows.
 special={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
 counts=np.bincount(sum([s[o:]for s,o in zip(S,read(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json')['cuts'])],[]),minlength=83)
 n=int(counts.sum());chi=float(((counts-n/83)**2/(n/83)).sum())
 r.update(CMm=bool(mf and nf),CM5F=bool(raw and nf and r['largest']<=5 and ss.count(5)>=12),LATE4=b[3]>=28 and b[2]<=24,E8=sum(r['lag'][:8])/r['S2']if r['S2']else None,W=2*r['gap_counts'][0]+r['gap_counts'][1],region=all(a<=x<=b for x,(a,b)in zip(r['gap_counts'],read(D/'PROTOCOL.json')['region'])),occupancy=counts.tolist(),occupancy_chi=chi,all83=bool(sum(counts>0)==83))
 r['region_LATE5']=bool(r['region']and r['LATE5']);r['source_hash']=None
 return r

def observe(S,trial,arm,stage,extra=None):
 r,H=measure(S);r=enrich(r,S)
 # Exact count of nonbase raw windows for the legacy CM5F card.
 special={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
 r['extras']=sum((h['i'],h['j'],h['s'],h['u'],h['n'])not in special for h in H)
 nf=not r['doubles']and 45<=r['S2']<=95 and r['bins'][0]<=6 and r['bins'][1]>=8 and 327<=r['R']<=399 and 100<=r['J']<=122
 raw=r['passages']>=18 and r['extras']>=13 and r['closures']>=69 and r['noncommuting']>=119 and r['triangle_agreements']>=25 and not r['triangle_failures']
 r['CM5F']=bool(raw and nf and r['largest']<=5 and r['component_sizes'].count(5)>=12)
 r.update(trial=trial,arm=arm,stage=stage,packet_hash=hashlib.sha256(canon(S).encode()).hexdigest(),**(extra or {}))
 return r,H

NULL_LIB=None
def null(S,H,trial,arm):
 global NULL_LIB
 if NULL_LIB is None:
  NULL_LIB=C.CDLL(str(G/'source872.dylib'));NULL_LIB.null759.argtypes=[C.c_void_p]*5+[C.c_uint64]+[C.c_void_p]*3
 mask=[0]*1027;fixed=[0]*1027
 for b in range(9):
  end=max(next((t for t,(x,y)in enumerate(zip(S[b],S[j]))if x!=y),min(len(S[b]),len(S[j])))for j in range(9)if j!=b)
  for t in range(min(len(S[b]),end+1)):fixed[OFF[b]+t]=1
 for h in H:
  for t in range(h['n']):mask[OFF[h['i']]+h['s']+t]=1;mask[OFF[h['j']]+h['u']+t]=1
 arr=[np.array(v,np.int32)for v in [sum(S,[]),mask,fixed,OFF,L]];out=np.empty(1027,np.int32);perm=np.empty(83,np.int32);info=np.zeros(11,np.int32)
 rc=NULL_LIB.null759(*[a.ctypes.data for a in arr],seed('null759',trial,arm),out.ctypes.data,perm.ctypes.data,info.ctypes.data);assert rc==0,rc
 Sn=[out[o:o+n].tolist()for o,n in zip(OFF,L)]
 for b in range(9):assert collections.Counter(S[b])==collections.Counter(Sn[b]);assert all(a!=c for a,c in zip(Sn[b],Sn[b][1:]));assert all(S[b][t]==Sn[b][t]for t in range(L[b])if fixed[OFF[b]+t])
 for h in H:
  a=Sn[h['i']][h['s']:h['t']];b=Sn[h['j']][h['u']:h['v']];f={};iv={}
  for x,y in zip(a,b):assert f.setdefault(x,y)==y and iv.setdefault(y,x)==x
 return Sn,dict(parent_arm=arm,parent_hash=hashlib.sha256(canon(S).encode()).hexdigest(),permutation=perm.tolist(),accepted_permutation_swaps=int(info[0]),free=int(info[1]),changed=int(np.sum(out!=arr[0])),attempts=info[2:].tolist())
