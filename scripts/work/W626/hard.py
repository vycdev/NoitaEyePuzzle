from replay import *
from itertools import combinations

def physical():
    raw=json.loads((ROOT/'data/derived/messages.json').read_text())['messages']
    wires=[]
    for panel in PANELS:
        message=raw[('east' if panel[0]=='E' else 'west')+panel[1]]
        rows=message['rows']
        seq=[]
        for a,b in zip(rows[::2],rows[1::2]):
            t,u=list(a),list(b)
            while t or u:
                seq.append(25*t.pop(0)+5*t.pop(0)+u.pop(0))
                if u or t:
                    j=u.pop(0)
                    seq.append(25*u.pop(0)+5*j+t.pop(0))
        assert seq==message['values'] and seq[1]==66
        wires.append(bytes(seq[2:]))
    assert set().union(*wires)==set(range(83))
    return wires

def trial(t,k,arm):
    g=rng(arm,k)
    deck=list(range(83))
    g.shuffle(deck)
    if deck[0]==66:deck.reverse()
    y=[deck[v] for v in codes(t)]
    def legal(y):
        return all(a!=b for a,b in zip([66]+y,y))
    assert legal(y)
    moves=list(combinations(range(len(t)//2,len(t)),2))
    g.shuffle(moves)
    for i,j in moves:
        if y[i]==y[j]:continue
        z=y.copy()
        z[i],z[j]=z[j],z[i]
        if legal(z) and codes(z)!=codes(y):
            assert Counter(z)==Counter(y)
            return y,z,i,j
    raise AssertionError('no hard exchange')

def main():
    start=perf_counter()
    wire=physical()
    assert wire==eyes()[1]
    ref=json.loads((OUT/'primary.json').read_text())
    rows={}
    for lang in BOOKS:
        vv=verse(lang)
        for s,r in product(range(2),repeat=2):
            key=f'{lang}-{s}{r}'
            runs=[literal(w,s,r) for w in vv]
            fail=[]
            for c,best in enumerate(ref['rows'][key]['best']):
                for k,(j,h,i) in enumerate(best):
                    x=runs[h-1][0][i:i+W[k]]
                    y=wire[k]
                    assert brute(x,y)==j
                    u=next(p for p in range(j) if (x[p]==x[j])!=(y[p]==y[j]))
                    fail.append([c,k,h,i,u,j,x[u]==x[j]])
            cases=[]
            for k,L in enumerate(W):
                for clipped in range(2):
                    for h,(x,b) in enumerate(runs,1):
                        starts=(i for i in range(len(x)-L+1) if
                                (x[i][1] and i>0 if clipped else i in b and i+L in b))
                        i=next((i for i in starts if len(set(x[i:i+L]))<=83),None)
                        if i is not None:break
                    else:
                        cases.append([k,clipped,None])
                        continue
                    lo=max(0,i-24)
                    z=x[lo:i+L+24]
                    cuts=sum(1<<(j-lo) for j in b if lo<=j<=lo+len(z))
                    eq=pairbits(z,L)
                    d=dist(z)
                    t=x[i:i+L]
                    y,bad,u,v=trial(t,k,key+str(clipped))
                    for target in [y,bad]:
                        p=dist(target)
                        n=len(z)-L+1
                        hist=[[0]*(L+1) for _ in range(2)]
                        for j in range(n):
                            c=int(j+lo not in b or j+lo+L not in b)
                            hist[c][prefix(d,j,p)]+=1
                        assert hist==scan(eq,target,n,cuts)[0]
                        length=brute(t,target)
                        assert prefix(d,i-lo,p)==length and (length==L)==(target==y)
                        at=scan(pairbits(t,L),target,1,1|(1<<L))[0]
                        assert at[0][length]==1
                    cases.append([k,clipped,h,i,int(i in b),u,v,length,len(set(t))])
            rows[key]=dict(failures=fail,cases=cases)
            print(key,sum(c[2] is not None for c in cases),flush=True)
    save('hard',dict(rows=rows,elapsed=perf_counter()-start))
if __name__=='__main__':
    main()
