"""Exploratory word-reset overlaps, counting both orders."""
from screen import data,tags,canon,OUT
from period import load_packets
from collections import Counter
import json,time

def main():
    start=time.perf_counter()
    _,seqs,_=data()
    ws=['SALAISUUKSIA','SALAISUUDET']
    pats=[canon(tags(w,'V')) for w in ws]
    hist={a:Counter() for a in ('N1pairs','N1same','rowpairs','rowsame')}
    for k,ps in enumerate(load_packets()):
        count=equal=0
        if not k:assert ps==seqs
        for p in ps:
            hits=[]
            for pat in pats:
                n=len(pat)
                first=[i for i in range(len(p)-n+1) if canon(p[i:i+n])==pat]
                eq=[(i,j) for i,j in enumerate(pat) if i!=j]
                second=[i for i in range(len(p)-n+1) if all(p[i+a]==p[i+b] for a,b in eq) and len(set(p[i:i+n]))==len(set(pat))]
                assert first==second
                hits.append(first)
            count+=sum(i+12<=j or j+11<=i for i in hits[0] for j in hits[1])
            equal+=len(set(hits[0])&set(hits[1]))
        if not k:
            obs={'pairs':count,'same':equal}
        else:
            arm='N1' if k<=999 else 'row'
            hist[arm+'pairs'][count]+=1
            hist[arm+'same'][equal]+=1
    tails={k:(1+sum(v for c,v in h.items() if c>=obs['pairs' if k.endswith('pairs') else 'same']))/1000 for k,h in hist.items()}
    out=dict(obs=obs,hist=hist,tails=tails,patterns=pats,seconds=time.perf_counter()-start)
    print(out)
    (OUT/'isolated.json').write_text(json.dumps(out,indent=1)+'\n')
if __name__=='__main__':main()
