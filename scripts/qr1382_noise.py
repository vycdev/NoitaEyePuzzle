"""Recycled noise alignment, finite generator probes and matched image controls."""
from qr1382_common import *
check('stage3_begin')
import numpy as np
from collections import defaultdict,Counter
im,mod=image();W=468
base=np.full((W,W),255,np.int16);base[36:432,36:432]=np.kron(np.where(mod,0,255),np.ones((12,12),np.int16))
v=im[:,:,:3].astype(np.int16);noise=v-base[:,:,None]
clipped=(v==base[:,:,None]);negative=np.where(base[:,:,None]==0,clipped,~clipped)
rows=np.concatenate([negative[:,:,k] for k in range(3)])
N=len(rows);packed=np.packbits(rows,axis=1)
# Exact 32-bit anchor windows propose alignments; verify signs over >=120 pixels.
from qr1382_noise_align import alignments
pairs=alignments(rows);print('verified pairs',len(pairs),flush=True)
np.save(BULK/'noise_sign_rows.npy',rows);np.save(BULK/'noise.npy',noise);np.save(BULK/'base.npy',base)
(BULK/'noise_pairs.json').write_text(json.dumps(pairs,separators=(',',':'))+'\n')
byrow=defaultdict(list)
for a,b,s,eq,n,h in pairs:
    byrow[a].append((b,s,eq,n));byrow[b].append((a,-s,eq,n))
print('rows covered',len(byrow),'degree',Counter(map(len,byrow.values())),flush=True)
# Offset constraints O[j]-O[i]=shift from row_i[x+shift] == row_j[x].
adj=defaultdict(list)
for a,b,s,*_ in pairs:adj[a].append((b,s));adj[b].append((a,-s))
offsets={};components=[];conflicts=[]
for root in range(N):
    if root in offsets:continue
    offsets[root]=0;stack=[root];comp=[]
    while stack:
        i=stack.pop();comp.append(i)
        for j,delta in adj[i]:
            want=offsets[i]+delta
            if j in offsets:
                if offsets[j]!=want:conflicts.append((i,j,want-offsets[j]))
            else:offsets[j]=want;stack.append(j)
    components.append(comp)
print('components',Counter(map(len,components)),'conflicts',len(conflicts),flush=True)
# Pair residuals: only uncensored values with the same sign may be compared.
res=Counter();counts=[]
for i,j,s,*_ in pairs:
    ci,ri=divmod(i,W);cj,rj=divmod(j,W);lo=max(0,-s);hi=min(W,W-s)
    ai=np.arange(lo+s,hi+s);bj=np.arange(lo,hi)
    aa=noise[ri,ai,ci];bb=noise[rj,bj,cj]
    vis=(aa!=0)&(bb!=0)&(np.sign(aa)==np.sign(bb))&(np.abs(aa)<255)&(np.abs(bb)<255)
    ds=(aa-bb)[vis]
    res.update(ds.tolist());counts.append((i,j,s,int(vis.sum()),int(np.count_nonzero(ds))))
(BULK/'noise_pair_residual_counts.json').write_text(json.dumps(counts,separators=(',',':'))+'\n')
# Every row's best partner is recorded as (channel,row), with offset/sign quality.
best=[]
for i in range(N):
    if i not in byrow:continue
    j,s,eq,n=max(byrow[i],key=lambda z:(z[2]/z[3],z[3]))
    best.append({'row':i,'partner':j,'shift':s,'equal_signs':eq,'overlap':n,'component':next(k for k,c in enumerate(components) if i in c),'offset':offsets[i]})
dump('noise_rows.json',best)
visible=np.abs(noise[noise!=0]);receipt={'rows':N,'covered_rows':len(byrow),'verified_pairs':len(pairs),'component_sizes':sorted(map(len,components),reverse=True),'offset_cycle_conflicts':len(conflicts),'offset_cycle_conflict_sizes':dict(Counter(v for _,_,v in conflicts)),'pair_shift_histogram':dict(Counter(s for _,_,s,*_ in pairs)),'residual_histogram':dict(res),'visible_sigma_rms':float(np.sqrt(np.mean(visible.astype(float)**2))),'visible_mean':float(visible.mean()),'clipped_fraction':float(clipped.mean())}
dump('stage3_alignment.json',receipt);print(json.dumps({k:v for k,v in receipt.items() if k!='pair_shift_histogram'},indent=2));check('stage3_alignment_checkpoint')
