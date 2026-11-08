"""Legal contrasts: fixed structural locks with host-legal tail swaps."""
from m107_1211_common import *
from m107_1211_models import encode,draw,designs,rankperm,chart
from m107_1211_stage1 import data_text

def pattern(v):
 d={};return [d.setdefault(x,len(d))for x in v]
def detect(packet):
 # Exact maximal equality-pattern windows; use the pinned independent public
 # detector through its read-only already-built1209 library, no new compiler.
 import ctypes,numpy as np
 a=np.array(sum(packet,[]),dtype=np.int32);length=np.array(list(map(len,packet)),dtype=np.int32);out=np.zeros((8192,10),dtype=np.int32);maps=np.zeros((8192,83),dtype=np.int32)
 f=ctypes.CDLL(str(ROOT/'generated/pfx1209/independent.dylib')).detect1065;f.argtypes=[ctypes.c_void_p]*4+[ctypes.c_int];n=f(a.ctypes.data,length.ctypes.data,out.ctypes.data,maps.ctypes.data,8192);assert n>=0
 return [dict(zip(['i','j','s','t','u','v','d','n','rich','literal'],map(int,r)))for r in out[:n]]
def main():
 clock('stage1_contrast');cfg=designs(2)[0];base=read(ROOT/'generated/m106_1204/answers/contract_PFXCOUNT7.json');pt=base['plaintext'];key=base['key'];sig=base['sigma'];ct=base['ciphertext'];assert encode(cfg,key,sig,pt)==ct
 hits=detect(ct);fixed=[set(range(49))for _ in L]
 for h in hits:
  for b,s in[(h['i'],h['s']),(h['j'],h['u'])]:fixed[b].update(range(max(0,s-1),min(L[b],s+h['n']+1)))
 # At t>=49 the context is frozen. Changing a free suffix letter leaves all
 # other emissions unchanged. Only swaps with legal source letters at BOTH
 # positions are admitted; per-body ciphertext histograms remain exact.
 inverse={}
 for b,row in enumerate(pt):
  v=2*(sum(a in(0,4,8,14,20,24)for a in row[:24])%7)
  for t in range(49,L[b]):
   j=(t-ALIGN[b]+key['offsets'][b]+v)%key['period']+key['period']*key['rank'];inverse[b,t]={sig[chart(b)[rankperm(j)[(key['multiplier']*pow(a+1,key['power'],83)+key['shift'])%83]]]:a for a in range(27)}
 rows=[];batch=[]
 for i in range(8):
  rng=random.Random(1211020000+i);cc=[r.copy()for r in ct];pp=[r.copy()for r in pt];swaps=0
  for z in range(100000):
   b=rng.randrange(9);free=[t for t in range(49,L[b])if t not in fixed[b]]
   if len(free)<2:continue
   t,u=rng.sample(free,2);x,y=cc[b][t],cc[b][u]
   if x==y or y not in inverse[b,t]or x not in inverse[b,u]:continue
   cc[b][t],cc[b][u]=y,x
   if any(cc[b][s]==cc[b][s+1]for s in {t-1,t,u-1,u}if 0<=s<L[b]-1):cc[b][t],cc[b][u]=x,y;continue
   pp[b][t]=inverse[b,t][y];pp[b][u]=inverse[b,u][x];swaps+=1
   changes=sum(a!=b for a,b in zip(sum(cc,[]),sum(ct,[])))
   if changes>=40 and swaps>=30:break
  assert changes>=30 and encode(cfg,key,sig,pp)==cc
  checks=dict(first49=all(a[:49]==b[:49]for a,b in zip(ct,cc)),fixed=all(ct[b][t]==cc[b][t]for b in range(9)for t in fixed[b]),histograms=all(collections.Counter(a)==collections.Counter(b)for a,b in zip(ct,cc)),isomorphs=all(pattern(cc[h['i']][h['s']:h['t']])==pattern(cc[h['j']][h['u']:h['v']])for h in hits),no_doubles=all(a!=b for r in cc for a,b in zip(r,r[1:])),not_global_rename=pattern(sum(cc,[]))!=pattern(sum(ct,[])))
  assert all(checks.values());tag=f'contrast{i}';answer=dict(config=cfg,key=key,sigma=sig,plaintext=pp,ciphertext=cc);write(G/f'answers/{tag}.json',answer);spec=dict(config=cfg,ct=cc,supplied=key,sigma=sig);batch.append('0\n'+data_text(spec,30));rows.append(dict(tag=tag,seed=1211020000+i,changes=changes,swaps=swaps,checks=checks,answer=pin(G/f'answers/{tag}.json'),known_legal_witness=True))
 ip=G/'inputs/contrast_batch.txt';ip.write_text(str(len(batch))+'\n'+''.join(batch));res=wave([('contrast_full',[str(G/'core'),str(ip),str(G/'outputs/contrast_batch.jsonl'),'-1'],120)],'contrast_full');outs=[json.loads(s)for s in(G/'outputs/contrast_batch.jsonl').read_text().splitlines()];assert all(x['status']=='SURVIVES'for x in outs)
 for row,o in zip(rows,outs):row['full_filter']=o
 dump('CONTRAST1211',dict(utc=utc(),n=8,SAT=8,SAT_fraction=1.0,rows=rows,law='Eight fresh tail-swap draws from a legal synthetic structural base, retaining its exact first49/openings/detectedisomorphs/borders and per-body histograms. Remaining emissions are host-legal under the same complete key, so all are legal SAT members.',limitation='Locks are synthetic legal-base values, not literal Eye values. The Eye and its eight parents form a separate exposed locked-value cohort. This contrast is not an unconditional random-null SAT-rate estimate.',matched_to_Eye_geometry=True,physical_reencryption=True,detector=pin(ROOT/'generated/pfx1209/independent.dylib')))
if __name__=='__main__':main()
