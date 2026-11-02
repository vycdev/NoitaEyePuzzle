from runtime885 import *
from scipy.stats import norm
clock('yield_before');tic=time.monotonic();keybatch(128,885100000,'yield_keys')
counts={};pack=(G/'yield_packets.jsonl').open('w');forecast={}
for m in ['I_ARC','K_N1']:
 for cell in ['REAL','SUM_F']:
  z=np.zeros((5,6,2),dtype=np.int64)
  for i in range(128):
   t=885100000+i;s=real_source(cell,t,i);k=key(t,s['A'],m);S=cipher(s['pt'],k,m)
   for a,b,tim,bin,dep in slots(s['pt']):z[bin,dep,0]+=S[a][tim]==S[b][tim];z[bin,dep,1]+=1
   if i==0:
    # Separate explicit backward-run recount on one whole block in every cell.
    zz=np.zeros((5,6,2),dtype=np.int64)
    for a in range(8):
     for b in range(a+1,9):
      f=FORK[a,b]
      for lag in range(1,65):
       at=f+lag
       if at>=min(L[a],L[b]):continue
       d=0;v=at
       while v>f and s['pt'][a][v]==s['pt'][b][v]:d+=1;v-=1
       bb=next(j for j,(lo,hi)in enumerate(BINS)if lo<=lag<=hi);zz[bb,min(d,5),0]+=int(S[a][at]==S[b][at]);zz[bb,min(d,5),1]+=1
    assert np.array_equal(z,zz)
   pack.write(canon(dict(cell=cell,machine=m,index=i,pt=s['pt'],S=S,key=k))+'\n')
   if i%32==31:clock('yield_progress',cell=cell,machine=m,n=i+1,seconds=time.monotonic()-tic)
  counts[m+'__'+cell]=z.tolist()
pack.close();table={}
for m in ['I_ARC','K_N1']:
 a=np.array(counts[m+'__REAL'])+np.array(counts[m+'__SUM_F']);out=[]
 for b in range(5):
  out.append([])
  for d in range(6):
   k,n=map(int,a[b,d]);p=k/n if n else 0;den=1+1.96**2/n if n else 1;mid=(p+1.96**2/(2*n))/den if n else 0;rad=1.96*math.sqrt(p*(1-p)/n+1.96**2/(4*n*n))/den if n else 0
   out[-1].append(dict(k=k,n=n,rate=p,Wilson95=[max(0,mid-rad),min(1,mid+rad)]))
 table[m]=out
for c in ['BIN_F','RUN_F','PAIR_F']:
 pred={m:[]for m in table}
 for i in range(128):
  s=real_source(c,885110000+i,i);z,_=depths(s['pt'])
  for m in table:
   bins=[sum(z[b][d]*table[m][b][d]['rate']for d in range(6))for b in range(5)];pred[m].append(bins)
 forecast[c]={m:dict(S2=statistics.median(sum(x[:4])for x in v),bins=[statistics.median(x[b]for x in v)for b in range(5)])for m,v in pred.items()}
old=read(ROOT/'results/k0_redteam_dose_20261102/B_MAIN.json')
write(D/'YIELD.json',dict(counts=counts,pooled_table=table,forecasts=forecast,recount_blocks=4,seconds=time.monotonic()-tic,old_main=old.get('groups',{})))
checkpoint('yield_complete',seconds=time.monotonic()-tic)
