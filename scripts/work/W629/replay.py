"""Independent CSV replay and exact necessary conditions for displaced entries."""
import csv, json, time, math
from collections import Counter, defaultdict
from itertools import permutations, product, combinations
from pathlib import Path

OUT=Path('results/work/W629')
names='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
intro=['A NEW WELL HIDDEN BIOME','NEW WORK IN PROGRESS AREA']
tail=['DEEP UNDERGROUND','MAKES A SECRET RITUAL EASIER']


def data():
    x={n:[] for n in names}
    with open('data/derived/trigrams.csv') as f:
        for r in csv.DictReader(f):
            n=r['message'][0].upper()+r['message'][-1]
            if int(r['index'])==0: continue
            assert len(x[n])+1==int(r['index'])
            x[n].append(int(r['value']))
    for v in x.values(): assert v.pop(0)==66
    return x


def pattern(parts,mode):
    w=' '.join(parts).split()
    if mode=='letters': w=list(''.join(w))
    a=[]
    for z in w:
        a.append(z+'*' if a and z==a[-1] else z)
    return a


def failure(z,v):
    for j in range(len(v)):
        for i in range(j):
            if (v[j]==v[i])!=(z[j]==z[i]):
                return [i,j,'merged' if v[j]==v[i] else 'lost']
    return [None,len(v),None]


def which(parts,k):
    for key,n in parts:
        if k<n: return key
        k-=n
    return 'full'


def group_errors(t,v,h):
    errors=Counter()
    for i in range(12):
        for j in range(12):
            if (t[0][i]==t[1][j])!=(v[0][i]==v[1][j]):
                errors[('open' if i<h else 'fixed')+'-'+('open' if j<h else 'fixed')]+=1
    return errors


def audit(x,mode,ref):
    t=[pattern([a]+tail,mode) for a in intro]
    a,b=map(len,t)
    ha,hb=[len(pattern([z],mode)) for z in intro]
    d=len(pattern(tail[:1],mode))
    aa=[('A.opening',ha),('A.place',d),('A.action',a-ha-d)]
    bb=[('B.opening',hb),('B.place',d),('B.action',b-hb-d)]
    for z,expected in zip(t,ref['single']):
        e=defaultdict(list)
        for p,row in x.items():
            for j in range(len(row)-len(z)+1):
                e[failure(z,row[j:j+len(z)])[1]].append([p,j+1])
        assert e[max(e)]==expected['ties'] and e[len(z)]==expected['hits']
        assert {str(k):len(v) for k,v in e.items() if v}==expected['hist']
    out={}
    for arm,here in [('start',1),('after24',24),('all',None)]:
        expected=ref['arms'][arm]
        f=Counter()
        rev=Counter()
        first=defaultdict(list)
        cross=[]
        deepest=[]
        bound=[0,0,0]
        for p,q in permutations(names,2):
            for j in range(min(len(x[p])-a,len(x[q])-b)+1):
                if here and j+1!=here: continue
                u,v=x[p][j:j+a],x[q][j:j+b]
                fail=failure(t[0]+t[1],u+v)
                k=fail[1]
                f[which(aa+bb,k)]+=1
                rev[which(bb+aa,failure(t[1]+t[0],v+u)[1])]+=1
                first[k].append([p,q,j+1]+fail)
                if k>=a:
                    pairs=[(i,r) for i in range(a) for r in range(k-a) if u[i]==v[r]]
                    for h,cond in enumerate([lambda i,r:i<ha and r<hb,lambda i,r:i<ha or r<hb,lambda i,r:True]):
                        bound[h]=max(bound[h],len({u[i] for i,r in pairs if cond(i,r)}))
                    if failure(t[1],v)[1]==b:
                        assert mode=='words'
                        cross.append([p,q,j+1,group_errors(t,[u,v],5)])
                    if k>=a+hb:
                        deepest.append(dict(coord=[p,q,j+1],A=u,B=v,
                            equal_cross=[[i,r] for i in range(a) for r in range(b) if u[i]==v[r]],
                            expected_cross=[[i,r] for i in range(a) for r in range(b) if t[0][i]==t[1][r]],
                            within_B=failure(t[1],v)))
        assert f==expected['first'] and first[max(first)]==expected['ties']
        assert len(cross)==expected['unlinked'] and bound==expected['bindings_max']
        out[arm]=dict(reverse=rev,cross=cross,deep=deepest)
    return out


def runs(x):
    # Longest exact substring, dynamic programming along each diagonal.
    hist=Counter()
    longest=[]
    for p,q in combinations(names,2):
        prev=[0]*(len(x[q])+1)
        for i,g in enumerate(x[p]):
            cur=[0]
            for j,z in enumerate(x[q]):
                k=prev[j]+1 if g==z else 0
                cur.append(k)
                if k:
                    if not hist or k>max(hist): longest=[]
                    if not hist or k>=max(hist): longest.append([p,i+2-k,q,j+2-k])
                    hist[k]+=1
            prev=cur
    return dict(counts=hist,longest=longest)


def suffix(x,mode):
    z=pattern(tail,mode)
    n=len(z)
    windows=defaultdict(list)
    singles=Counter()
    best=0
    for p,row in x.items():
        for i in range(len(row)-n+1):
            w=row[i:i+n]
            k=failure(z,w)[1]
            best=max(k,best)
            if k==n:
                singles[p]+=1
                windows[tuple(w)].append((p,i))
    pairs=[(p,i,q,j) for group in windows.values() for (p,i),(q,j) in permutations(group,2) if p!=q]
    direct=[(p,i,q,j) for p,q in permutations(names,2)
            for i in range(len(x[p])-n+1) for j in range(len(x[q])-n+1)
            if x[p][i:i+n]==x[q][j:j+n] and failure(z,x[p][i:i+n])[1]==n]
    assert set(pairs)==set(direct)
    return dict(length=n,best=best,singles=singles,pairs=len(pairs)),pairs


def multiset(v):
    return sorted(Counter(v).values())


def orders(u,v):
    # Across openings NEW must be the only common type. A in opening
    # one must occur once in the five-word action. All else is distinct.
    if len(set(u[:5]))!=5 or len(set(v[:5]))!=5 or len(set(v))!=12: return 0
    if len(set(u[:5])&set(v[:5]))!=1 or len(set(u[:5])&set(u[5:7])): return 0
    if len(set(u[:5])&set(u[7:]))!=1: return 0
    assert u[5:]==v[5:]
    return math.factorial(3)*math.factorial(4)*2*math.factorial(4)


def displace(x,pairs):
    candidates=[]
    for p,i,q,j in pairs:
        if min(i,j)<5: continue
        u=x[p][i-5:i+7]
        v=x[q][j-5:j+7]
        n=orders(u,v)
        # Second route: enumerate the two NEW positions and the two A
        # positions as the only cross-opening and non-suffix repeat edges.
        count=0
        if multiset(u+v)==[1]*7+[2]*7+[3]:
            for e,h,f,g in product(range(5),range(5),range(5),range(7,12)):
                if e!=f and u[e]==v[h] and u[f]==u[g]:
                    count+=6912
        assert n==count
        fixed=failure(pattern([intro[0]]+tail,'words')+pattern([intro[1]]+tail,'words'),u+v)[1]==24
        candidates.append([p,i-4,q,j-4,n,fixed])
    return candidates


def main():
    start=time.monotonic()
    x=data()
    ref=json.loads((OUT/'screen.json').read_text())
    out=dict(runs=runs(x))
    for mode in ('letters','words'):
        out[mode]=audit(x,mode,ref[mode])
        out[mode]['suffix'],pairs=suffix(x,mode)
        if mode=='words':
            out['orders']=displace(x,pairs)
    # Edge plant: unequal offsets, only NEW and the seven suffix symbols shared across entries.
    test={p:[] for p in names}
    test['E1']=[8,7,9,10,11,0,1,2,8,4,5,6]
    test['W1']=[17,18,7,12,13,14,15,0,1,2,8,4,5,6]
    assert ['E1',1,'W1',3,6912,True] in displace(test,suffix(test,'words')[1])
    test['W1'][-1]=16
    assert not displace(test,suffix(test,'words')[1])
    out['seconds']=time.monotonic()-start
    (OUT/'replay.json').write_text(json.dumps(out,indent=1)+'\n')
    print(out['runs'],len(out['orders']),sum(r[4] for r in out['orders']),out['seconds'])
    for m in ['letters','words']:
        print(m,out[m]['suffix'],out[m]['all']['reverse'],out[m]['all']['deep'])
    print(Counter(tuple(sorted(r[-1])) for r in out['words']['all']['cross']))


if __name__=='__main__': main()
