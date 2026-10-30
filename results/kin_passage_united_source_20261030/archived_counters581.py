"""Independent return, run and masked-coverage counters; no Eye ciphertext input."""
import itertools, math
PAIRS=list(itertools.combinations(range(9),2))
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
DESIGNATED={(0,1),(6,8)}
FLOORS={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
def role(i,j):
    if j<=2:return 24
    if i>=6:return 20
    if i==4 and j>=6:return 9
    if i>=3:return 5
    return 2
def count(bodies):
    pairs=[]; lag=[0]*64; ops=[0]*64; longest=0
    for i,j in itertools.combinations(range(len(bodies)),2):
        a,b=bodies[i],bodies[j];n=min(len(a),len(b));d=0
        while d<n and a[d]==b[d]:d+=1
        h=[];o=[];run=0
        for k in range(1,65):
            valid=0<d<n and d+k<n
            eq=valid and a[d+k]==b[d+k]
            h.append(int(eq));o.append(int(valid));lag[k-1]+=int(eq);ops[k-1]+=int(valid)
            run=run+1 if eq else 0;longest=max(longest,run)
        pairs.append({'i':i,'j':j,'lcp':d,'hits':sum(h[:32]),'opportunities':sum(o[:32])})
    s=sum(lag[:32]);design=sum(p['hits'] for p in pairs if (p['i'],p['j']) in DESIGNATED)
    return {'pairs':pairs,'lag_counts':lag,'opportunities':ops,'S2':s,'background':(s-design)/1088,
            'designated_share':design/s if s else None,
            'role_E1W1_share':next((p['hits']/s for p in pairs if (p['i'],p['j'])==(0,1)),None) if s else None,
            'role_E4E5_share':next((p['hits']/s for p in pairs if (p['i'],p['j'])==(6,8)),None) if s else None,
            'long_share':sum(p['hits'] for p in pairs if role(p['i'],p['j'])>=20)/s if s else None,
            'E8':sum(lag[:8])/s if s else None,'occ_1_4':sum(lag[:4])/sum(ops[:4]) if sum(ops[:4]) else None,
            'occ_5_8':sum(lag[4:8])/sum(ops[4:8]) if sum(ops[4:8]) else None,'Lmax':longest,
            'lag_bins':[sum(lag[a:b])/sum(ops[a:b]) if sum(ops[a:b]) else None for a,b in [(0,1),(1,2),(2,3),(3,4),(4,8),(8,16),(16,32),(32,64)]]}
def coverage(bodies):
    marks=[set() for _ in bodies]
    for i,j in PAIRS:
        a,b=bodies[i],bodies[j];cut=role(i,j);idx={}
        for t in range(cut,len(b)-15):idx.setdefault(tuple(b[t:t+16]),[]).append(t)
        for s in range(cut,len(a)-15):
            for t in idx.get(tuple(a[s:s+16]),[]):
                marks[i].update(range(s,s+16));marks[j].update(range(t,t+16))
    return sum(map(len,marks))/sum(map(len,bodies))
def quant(v):
    a=sorted(x for x in v if x is not None)
    return [a[max(0,math.ceil(len(a)*p)-1)] for p in (.025,.5,.975)] if a else None
def corner(r):
    return {'S2':45<=r['S2']<=95,'designated_share':r['designated_share'] is not None and r['designated_share']>=.25,
            'background':r['background']<=.05,'E8':r['E8'] is not None and r['E8']<=.30,
            'occ_1_4':r['occ_1_4'] is not None and r['occ_1_4']<=6/144,
            'occ_5_8':r['occ_5_8'] is not None and r['occ_5_8']>=8/144,
            **{'floor_'+k:v is True for k,v in r['hits'].items()}}
