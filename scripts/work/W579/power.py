"""Diagnostic calibration on partial, unedited verse and global label permutations."""
from time import monotonic
import json
import numpy as np
from sun import (OUT, C, START, L, SEG, ABC, ORDERS, T, books, load, trial, forward,
                 locations, rng, shuffle, plant, payload, score)


def inject(rows,f,K,m,side,i):
    tag = f'{m}-{side}-{i}'
    for rep in range(100):
        p = shuffle(rows,'bg-'+tag,rep)
        gen = rng('verse-'+tag,rep)
        starts = []
        for v in p[:3]:
            t = 0 if side=='left' else len(v)-1-m
            def emit(j):
                z = f[np.arange(t,t+m),list(K[j:j+m])].tolist()
                test = [v[t]]+z+v[t+m+1:t+m+2]
                if all(a!=b for a,b in zip(test,test[1:])):
                    return z
            for _ in range(2000):
                j = gen.randrange(len(K)-m+1)
                z = emit(j)
                if z:
                    break
            else:
                legal = [j for j in range(len(K)-m+1) if emit(j)]
                if not legal:
                    break
                j = gen.choice(legal)
                z = emit(j)
            starts.append(j)
            v[t+1:t+1+m] = z
        if len(starts)==3:
            return p,starts,rep
    raise RuntimeError(tag)


def partial(rows,K,inv,enc):
    out = {}
    for m in [12,24,36,48,60]:
        for side in ['left','right']:
            data = []
            for i in range(24):
                k = K[(i//2)%2][i]
                p,starts,rep = inject(rows,enc[i%2],k,m,side,i)
                for j,v in enumerate(p[:3]):
                    t = 0 if side=='left' else len(v)-1-m
                    assert bytes(inv[i%2,np.arange(t,t+m),v[1+t:1+t+m]])==k[starts[j]:starts[j]+m]
                s = trial(p,f'wire-{m}-{side}-{i}',inv)
                a = score(inv[:,C,payload(p)]).reshape(-1,2).max(axis=1)
                assert a[0]>=m and s['score']==a[0]
                s.update(ties=int(sum(a[1:]==a[0])),better=int(sum(a[1:]>a[0])),
                         starts=starts,background=rep)
                data.append(s)
            out[f'{m}-{side}'] = data
            print(m,side,sum(x['pass_both'] for x in data),np.median([x['ties'] for x in data]),
                  sum(x['p'][1]>.05 for x in data),flush=True)
    return out


def label_control(rows,K,inv,enc):
    perms = []
    for i in range(999):
        other = [x for x in range(83) if x!=66]
        rng('labels',i).shuffle(other)
        other.insert(66,66)
        perms.append(other)
    perm = np.array(perms)
    assert np.all(perm.argsort(axis=1)[np.arange(999)[:,None],perm]==np.arange(83))
    def calc(p):
        x = payload(p)
        actual = int(score(inv[:2,C,x]).max())
        y = perm[:,x]
        s = score(inv[:2,C,y]).T
        a,b = np.unravel_index(s.argmax(),s.shape)
        v = inv[b,C,y[a]]
        assert np.array_equal(perm[a].argsort()[enc[b,C,v]],x)
        return (1+int(sum(s.max(axis=1)>=actual)))/1000,s,a,b,v
    pos,neg = [],[]
    for i in range(24):
        pos.append(calc(plant(rows,K[(i//2)%2][i],enc[i%2],i))[0])
        neg.append(calc(shuffle(rows,'negative',i))[0])
    p,s,a,b,v = calc(rows)
    text = [''.join(ABC[z] for z in v[i:i+n-1]) for i,n in zip(START,L)]
    print(p,s.max(),a,b,sum(x<=.05 for x in pos),sum(x<=.05 for x in neg),*text,sep='\n',flush=True)
    return dict(p=p,scores=s.tolist(),best=[int(a),int(b)],text=text,positive=pos,negative=neg)


def main():
    start = monotonic()
    rows = list(load().values())
    inv = np.concatenate(list(map(locations,ORDERS)))
    enc = np.concatenate(list(map(forward,ORDERS)))
    K = list(books())
    def ties(v):
        same = (v[2:].reshape(119,2,T,83)==v[:2]).all(axis=-1)
        return np.logical_and.accumulate(same,axis=-1).sum(axis=0).tolist()
    t = ties(enc)
    assert t==ties(inv)
    print([a[:48] for a in t],flush=True)
    a = label_control(rows,K,inv,enc)
    data = partial(rows,K,inv,enc)
    out = dict(seconds=monotonic()-start,ties=t,global_control=a,partial=data)
    (OUT/'power.json').write_text(json.dumps(out,separators=(',',':'),ensure_ascii=False)+'\n')


if __name__=='__main__':
    main()
