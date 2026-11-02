from common881 import *
from studyA881 import key,packet
from reuse881 import source
from decision881 import *
from scipy.stats import fisher_exact

def run():
 clock('A_guard_power_before');tic=time.monotonic();sources=[source('FSL',881580000+i,i)for i in range(2)];rows=[];positive=0;guards=0
 with(G/'guard_power_rows.jsonl').open('w')as rf:
  for i in range(1024):
   t=881590000+i;s=sources[i%2];k=key(t,s['A'],'K0P','FIXED','legality');p=packet(s,k,'K0P_D0_FIXED_FSL',i,'guard_power');r=p['row'];r['key_trial']=t;rows.append(r);positive+=r['guards']>0;guards+=r['guards'];rf.write(canon(r)+'\n')
 pvalue=float(fisher_exact([[positive,1024-positive],[0,128]]).pvalue);z=finalA(rows,dict(complete=True,powered=True),dict(encoder=True,counters=True,sampler=pvalue>.002));z.update(keys=1024,positive_guard_keys=positive,total_guards=guards,guard_reference=[0,128],guard_two_sample_p=pvalue,seconds=time.monotonic()-tic,source_reuse='Two public FSL texts, one per language, shared across1024 fresh keys; texts are not under test. Each key traverses source/key/encoder/separate decoder/detector/row/final label. Guard is zero for every legal fixed/d0 K0 text, independently of source.')
 write(D/'A_FAULT_POWER4.json',z);checkpoint('A_guard_power_complete',keys=1024,label=z['label'],seconds=z['seconds'],guard_p=pvalue)
if __name__=='__main__':run()
