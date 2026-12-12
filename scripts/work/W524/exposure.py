"""Constructive marginal extrema and nested-mask accounting."""
from replay import *
def extreme(i,d,v,high):
    b=bodies[i].copy()
    front=[j for j in d if j<cuts[i]]
    back=[j for j in d if j>=cuts[i]]
    if not high: front,back=back,front
    eligible=[j for j in front if all(k in d or not 0<=k<len(b) or b[k]!=v for k in (j-1,j+1))]
    independent=[]
    for j in eligible:
        if j-1 not in independent: independent.append(j)
    bound=min(len(independent),sum(b[j]==v for j in d))
    def solve(path):
        if sum(b[j]==v for j in front)==bound: return path
        for j in eligible:
            if b[j]==v: continue
            for k in back:
                if b[k]!=v: continue
                b[j],b[k]=b[k],b[j]
                if all(a!=c for a,c in zip(b,b[1:])):
                    found=solve(path+[(j,k)])
                    if found is not None: return found
                b[j],b[k]=b[k],b[j]
        return None
    moves=solve([])
    assert moves is not None,(i,v,high)
    return sum(b[j]==v for j in d if j<cuts[i]),moves

if __name__=='__main__':
    report={}
    for key,d in [('body',design([0]*9,False)),('payload',design([1]*9,False)),
                  ('collapse',design(starts,False)),('A_only_payload',design([1]*9,True)),
                  ('primary',D),('strict',design([24]*9,True))]:
        tables=[]
        for g in G+[range(9)]:
            tables.append([[sum(t.values()),t[66],t[64],t[60]] for t in totals(d,g)])
        report[key]=dict(tables=tables)
        print(key,tables)
        if key in ['primary','strict']:
            proofs={v:[[extreme(i,r,v,h) for h in (False,True)] for i,r in enumerate(d)] for v in [66,64,60]}
            report[key]['proofs']=proofs
            for v,w in proofs.items():
                print(v,[[sum(w[i][h][0] for i in g) for h in (0,1)] for g in G])
    (out/'exposure.json').write_text(json.dumps(report))
