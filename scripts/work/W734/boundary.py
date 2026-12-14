"""Supplied synthetic 37-pool tests of the exact mark threshold.
Run after audit.py, or build('phase') as below.
"""
from common import (core,Random,perf_counter,save,Counter,corpus,LENS,FRAMES,
                    build,line,run,pack,MASK)
from window import joint
from phase import census


def generate(rng,fi,c,count):
    b,s=core.decks()[core.STOPS[(fi+c+count)%3]]
    p=b.index(5) if c==3 else None
    alpha,text=corpus(fi)
    common=[x for x,v in Counter(text).most_common(37-len(alpha))]
    # Limit the necessary >2-card census to exactly nine triples.
    ranked=[x for x,v in Counter(text).most_common()]
    labels=(ranked+[x for x in alpha if x not in ranked])[:len(alpha)]
    assert set(labels)==set(alpha)
    groups=[]
    slots=list(range(83))
    rng.shuffle(slots)
    for i in range(37):
        need=3 if i<9 else 2
        groups.append(tuple(sorted(slots[:need])))
        del slots[:need]
    assert not slots
    choices=[0,8]+rng.sample(range(1,8),count-2)
    starts=choices+[rng.choice(choices) for i in range(9-count)]
    rng.shuffle(starts)
    rows=[]
    retries=0
    for i,n in enumerate(LENS):
        j=rng.randrange(len(text)-n)
        r=[]
        last=p
        seen=Counter()
        streams=[core.draws(s,starts[i]+min(g)) for g in groups]
        for x in text[j:j+n-c]:
            a=labels.index(x)
            if x in common and seen[x]%2:
                a=len(labels)+common.index(x)
            seen[x]+=1
            g=groups[a]
            for _ in range(4096):
                v=g[streams[a](len(g))]
                if v!=last:
                    break
                retries+=1
            else:
                raise TimeoutError
            r.append(v)
            last=v
        rows.append(r)
    return (rows,p),groups,starts,retries


def overlap(f,groups):
    rows,p=f
    a,b=groups[-1]
    pool={a,b}
    spare=[x for x in range(83) if x not in pool and x!=p][:9]
    others=[x for x in range(83) if x not in pool and x not in spare]
    out=[]
    for r in rows:
        new=[]
        for i,x in enumerate(r):
            if x in spare:
                prev=new[-1] if new else p
                x=next(y for y in others if y!=prev and y not in r[i+1:i+2])
            new.append(x)
        assert all(x!=y for x,y in zip(new,[p]+new))
        out.append(new)
    return (out,p),[tuple(sorted((a,b,x))) for x in spare]


def test(mode,f,groups,starts,matching):
    z={core.mask(g) for g in groups if len(g)==3}
    assert len(z)==9
    stats,high=census(mode,83,f,8,6,z)
    key=sum(t*9**i for i,t in enumerate(starts))
    assert high[key]==9
    front,wire=pack(*f)
    task=line([mode,83]+front+[8,6,len(z),2]+wire)
    task+=''.join(line([g&MASK,g>>64]) for g in sorted(z))
    above,visits,marks,residual,price,left=map(int,run(task,'phase')[0].split())
    assert visits==9*above and above==stats['above']
    if matching:
        assert marks==9 and residual==above and left>=1 and price==37*60
    else:
        assert marks==1 and residual==0 and not left
    return above,left


def main():
    start=perf_counter()
    rng=Random(734)
    d=Counter()
    for fi in (0,1):
        for c in FRAMES:
            for count in range(6,10):
                f,groups,starts,retries=generate(rng,fi,c,count)
                assert all(joint(g,f,starts) for g in groups)
                d['verified_groups']+=len(groups)
                d['retries']+=retries
                d['FI' if fi else 'EN']+=1
                a=test(0,f,groups,starts,True)
                assert test(1,f,groups,starts,True)==a
                d['positive_schedules']+=a[0]
                d['after_support']+=a[1]
                if count==9:
                    f,groups=overlap(f,groups)
                    assert all(joint(g,f,starts) for g in groups)
                    x=test(0,f,groups,starts,False)
                    assert test(1,f,groups,starts,False)==x
                    d['overlap_packets']+=1
                    d['overlap_schedules']+=x[0]
            print(fi,c,d,flush=True)
    d['seconds']=round(perf_counter()-start,6)
    save('boundary',d)


if __name__=='__main__':
    build('phase')
    main()
