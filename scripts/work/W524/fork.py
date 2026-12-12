"""Preserve prefix values through divergence and compare to the primary law."""
from replay import *
from exact import counter
def test(arm):
    start=time.monotonic()
    rng=random_stream(arm,0)
    fork=[min(24,1+max(common(b,x) for x in bodies if x is not b)) for b in bodies]
    movable=design(fork,True) if arm=='fork' else D
    checks=[]
    for b,f in zip(bodies,movable):
        checks.append(([(j,b[k]) for j,i in enumerate(f) for k in (i-1,i+1)
                        if 0<=k<len(b) and k not in f],
                       [j for j in range(1,len(f)) if f[j]==f[j-1]+1]))
    def draw():
        p=[]
        for i,(b,f,(seams,pairs)) in enumerate(zip(bodies,movable,checks)):
            x=[b[j] for j in f]
            while True:
                rng.shuffle(x)
                if any(x[j]==v for j,v in seams): continue
                if any(x[j]==x[j-1] for j in pairs): continue
                break
            y=b.copy()
            for j,v in zip(f,x): y[j]=v
            if arm=='fork':
                assert all(min(24,common(y,z))==min(24,common(b,a)) for z,a in zip(p,bodies))
            p.append(y)
        return p
    q=score(bodies)[-1]
    obs=Counter(); dist=Counter(); tail=missing=0
    eligible=[v for v in candidates if counts[0][v]+counts[1][v]>=12]
    for _ in range(19999):
        b=draw()
        s,rs,r=score(b)
        tr,te=[Counter(b[i][j] for i in g for j in D[i] if j<cuts[i]) for g in G]
        obs.update(v for v in candidates+[66] if not te[v])
        dist[te[66]]+=1
        tail+=r>=q
        missing+=any(not tr[v] and not te[v] for v in eligible)
    report=dict(eligible=eligible,missing=missing,zero=obs,dist=dist,tail=tail,
                free=[sum(j<cuts[i] for j in f) for i,f in enumerate(movable)])
    if arm=='fork':
        prob=Fraction(1)
        for i in G[1]:
            assert not any(bodies[i][j]==66 for j in D[i] if j<cuts[i] and j not in movable[i])
            calc,rec=counter(bodies[i],movable[i],cuts[i])
            prob*=Fraction(calc(66),calc())
            rec.cache_clear()
        ref={66:float(prob)}
    else:
        assert tail==json.load(open(out/'replay.json'))['reference_tail']
        ref={int(k):p for k,p in json.load(open(out/'exact.json'))['zero_prob'].items()}
    report['exact66']=ref[66]
    err=max(abs(obs[v]/19999-p) for v,p in ref.items())
    report['max_error']=err
    assert err<math.sqrt(math.log(86000)/39998)
    print(arm,report,time.monotonic()-start,flush=True)
    return report
if __name__=='__main__':
    (out/'fork.json').write_text(json.dumps({arm:test(arm) for arm in ['reference','fork']}))
