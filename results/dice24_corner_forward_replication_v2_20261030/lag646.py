"""Raw post-fork equality arrays and corner decisions."""
from itertools import combinations

def lag(bodies, offset=0):
    hits=[0]*64; opp=[0]*64
    for a,b in combinations(bodies,2):
        n=min(len(a),len(b)); fork=next((i for i in range(n) if a[i]!=b[i]),n)
        if fork==0 or fork==n: continue
        for k in range(1,65):
            t=fork+k+offset
            if t<n:
                opp[k-1]+=1
                hits[k-1]+=a[t]==b[t]
    breaks=(0,4,8,16,32,64)
    counts=[sum(hits[a:b]) for a,b in zip(breaks,breaks[1:])]
    opportunities=[sum(opp[a:b]) for a,b in zip(breaks,breaks[1:])]
    s2=sum(hits[:32])
    return {'raw_hits':hits,'raw_opportunities':opp,'counts':counts,'opportunities':opportunities,'S2':s2,'E8':sum(hits[:8])/s2 if s2 else None,
            'occupancy':[h/o if o else None for h,o in zip(counts,opportunities)]}

def decide(v, faulty=None):
    closures=v['closures']>=69 and (v['closure_status']!='UNKNOWN' or faulty=='ignore_unknown')
    triangle=v['triangle_agreements']>=25 and (v['triangle_failures']==0 or faulty=='ignore_conflicts')
    j= v['passages']>=18 and v['extras']>=13 and closures and v['noncommuting']>=119 and triangle
    j6=j and v['max_offsets']>=4
    o=v['occupancy']; corner=45<=v['S2']<=95 and o[0] is not None and o[1] is not None and o[0]<=6/144 and o[1]>=8/144
    return {'J5':j,'J6':j6,'C5':(j6 if faulty=='bind_offset' else j) and corner,'C6':j6 and corner}
