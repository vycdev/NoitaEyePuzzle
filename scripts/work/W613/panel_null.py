from threshold import *
def rekey(P,i):
    r=rng('bijection',i);Q=[]
    for p in P:
        keys=sorted(set(range(83))-set(p[:24]));a=keys.copy()
        r.shuffle(a);m=dict(zip(keys,a))
        q=[m.get(v,v) for v in p]
        assert q[:24]==p[:24] and len(set(zip(p,q)))==len(set(p))==len(set(q))
        Q.append(q)
    return Q

def profile(s,parts,cap):
    by=clauses(parts)
    good=[()];counts=[1]
    for k in range(1,10):
        prev=set(good)
        good=[]
        for ids in itertools.combinations(range(9),k):
            if not all(a in prev for a in itertools.combinations(ids,k-1)):continue
            b,c=s(sum([by[i] for i in ids],[]),cap)
            if b!='-':
                check([parts[i] for i in ids],b,cap)
                good.append(ids)
        if not good:break
        counts.append(len(good))
    return counts

def main():
    s=Solver();P,S=read(); t=time.monotonic();out={}
    original=json.load(open(D/'screen.json'))
    for arm in ['bijection','N']:
        rows=[]
        for i in range(99):
            Q=rekey(P,i) if arm=='bijection' else control(P,arm,i)
            parts=split(Q,S,'inner')
            z,n=verify(sum(clauses(parts),[]),83)
            outcomes=[]
            for f in frames:
                a=pieces(Q,S,f)
                for cap in (83,42):
                    b,c=s(sum(clauses(a),[]),cap)
                    if b!='-':check(a,b,cap)
                    outcomes.append(b!='-')
            if arm=='N':assert outcomes==[x[1] for x in original['control']['N']['rows'][i]]
            profiles=[profile(s,parts,cap) for cap in (83,42)]
            assert (z!='-')==(len(profiles[0])==10)
            rows.append([outcomes,profiles,n])
        out[arm]=rows
        print(arm,Counter(tuple(row[0]) for row in rows),[Counter(len(row[1][k])-1 for row in rows) for k in (0,1)],flush=True)
    out['seconds']=time.monotonic()-t
    (D/'panels.json').write_text(json.dumps(out)+'\n')
if __name__=='__main__':main()
