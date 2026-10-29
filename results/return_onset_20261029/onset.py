"""Fresh implementation of the written first-mismatch return definition.

Deliberately independent of the step90, step98 and step103 implementations.
Only equality of same-clock labels in the supplied nine arrays is inspected.
"""
import statistics

BINS=((1,4),(5,8),(9,16),(17,32),(33,64))
CLUSTERS=((0,1,2),(3,5),(4,),(6,7,8))

def recount(bodies, drop=()):
    counts=[0]*64; opportunities=[0]*64; pairs=[]
    for i in range(len(bodies)):
        for j in range(i+1,len(bodies)):
            if i in drop or j in drop: continue
            a,b=bodies[i],bodies[j]
            limit=min(len(a),len(b))
            s=next((t for t in range(limit) if a[t]!=b[t]),limit)
            if not 0<s<limit: continue
            hits=[]
            for k in range(1,65):
                position=s+k
                if position>=limit: continue
                opportunities[k-1]+=1
                if a[position]==b[position]:
                    counts[k-1]+=1;hits.append(k)
            primary=[k for k in hits if k<=32]
            pairs.append(dict(i=i,j=j,s=s,hits=hits,onset=min(primary) if primary else None))
    s2=sum(counts[:32]); early=sum(counts[:8])
    onsets=[p['onset'] for p in pairs if p['onset'] is not None]
    return dict(lag_counts=counts, opportunities=opportunities,
                bins=[sum(counts[a-1:b]) for a,b in BINS], S2=s2,
                E8=early/s2 if s2 else None,
                P8=sum(o<=8 for o in onsets)/len(onsets) if onsets else None,
                median_onset=statistics.median(onsets) if onsets else None,
                pairs_with_returns=len(onsets), pairs=pairs)
