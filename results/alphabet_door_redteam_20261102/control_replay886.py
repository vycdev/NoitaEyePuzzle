from controls886 import *
checkpoint('control_replay_before');packets=list(lines(G/'controls/packets.jsonl'));pr=read(D/'PRICES.json')['K'];old=old_counts()
clean=finalize(packets,pr,old,complete=False);assert clean['A']==clean['B']=='INCOMPLETE'and clean['error']is None
p=copy.deepcopy(next(p for p in packets if p['cell']=='AK03'and not p['control']));k=p['key'];R=k['read'];k['bank_gaps']=[(R[(a+1)%len(R)]-R[a])%83 for a in range(len(R))];k['bank_gaps'].pop()
short=finalize([p],pr,old);assert short['A']==short['B']=='FAILED_CONTROL'and short['error']=='omitted bank gap'
p=copy.deepcopy(next(p for p in packets if not p['control']));p['row']['windows']=[[i,(i+1)%9,0,30,60]for i in range(9)];p['row']['closures']=0
nine=finalize([p],pr,old);assert nine['A']==nine['B']=='FAILED_CONTROL'
from scipy.stats import binomtest
shared=dict(k=20,n=1000,reference_k=2,reference_n=1000,fisher=fisher(20,1000,2,1000),wrong_one_sample=binomtest(20,1000,.002,alternative='greater').pvalue)
write(D/'CONTROL_REPLAY.json',dict(passed=True,clean_packets=len(packets),clean_final_labels={k:clean[k]for k in ['A','B','error']},short_gap_fault=short,nine_body_cap_fault=nine,two_sample_example=shared))
checkpoint('control_replay_complete',clean_packets=len(packets))
