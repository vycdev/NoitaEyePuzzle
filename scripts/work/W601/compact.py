"""Measure necessary slack for padded exact instruction hits."""
import io,json,time,subprocess,itertools
from padding import variants,choices
from signs import OUT,menu,rng,base,null,wordmap
from replay import flag
from textsupport import words


def layouts(d):
    for key,t,spans in menu():
        if '#' in t:
            continue
        w = [d.get(s,s) for s in words(key)]
        seams = [sum(map(len,w[:i])) for i in range(1,len(w)) if w[i-1][-1]==w[i][0]]
        m = spans[-1][0]
        for bits in range(1<<len(seams)):
            sel = [j for i,j in enumerate(seams) if (bits>>i)&1]
            u = ''.join(w)
            s = ''.join(flag(u[a:b]) for a,b in zip([0]+sel,sel+[len(u)]))
            if sum(c in s[:m] for c in s[m:])<4:
                continue
            slots = [j+sum(k<=j for k in sel) for j in range(len(u))]
            yield key,s,slots,m


def n24(xs,i):
    r = rng('N24',i)
    ys = []
    for x in xs:
        seq = list(x[24:])
        while True:
            r.shuffle(seq)
            y = x[:24]+tuple(seq)
            if base.legal(y):
                assert sorted(x)==sorted(y)
                ys.append(y)
                break
    return ys


def packet(buf,i,xs,templates):
    print(i,len(xs),len(templates),file=buf)
    for x in xs:
        print(len(x),*x,file=buf)
    for _,s,slots,_ in templates:
        print(s,*slots,file=buf)


def tests(buf):
    expect = {}
    for i in range(1,501):
        r = rng('compact',i)
        n = r.randrange(4,8)
        x = [66]+r.choices(range(5),k=10)
        t = ''.join(r.choices('ABCD',k=n))
        a = r.randrange(1,n)
        slots = [j+(j>=a) for j in range(n)]
        opts = [z for z in itertools.combinations(range(1,11),n)
             if z[a]-z[a-1]>=2 and base.pairs_ok(t,[x[j] for j in z])]
        expect[-i] = [1,int(bool(opts)),min((z[-1]-z[0]+1 for z in opts),default=999),
                      min((max(b-a-1 for a,b in zip(z,z[1:])) for z in opts),default=999)]
        packet(buf,-i,[x],[('',t,slots,0)])
    for i,(k,t,pos,m) in enumerate(layouts({}),1):
        r = rng('compactplant',i)
        seq = r.sample([v for v in range(83) if v!=66],len(set(t))+4)
        mapping = dict(zip(dict.fromkeys(t),seq))
        y = [66]
        for j,c in enumerate(t):
            if j and (pos[j]-pos[j-1]>1 or j%5==1):
                y.append(r.choice(seq[-4:]))
            y.append(mapping[c])
        assert base.legal(y)
        packet(buf,-500-i,[y],[(k,t,pos,m)])
        expect[-500-i] = len(y)-1
    return expect


def independently_impossible(x,t,pos,span,gap):
    # Enumerate repeated groups only, retaining the rank choices and the
    # slack sequence. Then fill singleton cells by physical order.
    bank = {c:choices(t,pos,x,c) for c in set(t) if t.count(c)>1}
    groups = sorted(bank,key=lambda c:(len(bank[c]),c))
    count = [0,0]
    def visit(h,chosen,used):
        if h<len(groups):
            for v,rows in bank[groups[h]]:
                if v in used:
                    continue
                new = dict(chosen)
                new.update({pos.index(j):1+j+s for j,s in rows})
                keys = sorted(new)
                if new[keys[-1]]-new[keys[0]]+pos[keys[0]]+pos[-1]-pos[keys[-1]]>=span:
                    continue
                if any(not (pos[b]-pos[a]<=new[b]-new[a]<=(gap+1)*(b-a)) for a,b in zip(keys,keys[1:])):
                    continue
                if visit(h+1,new,used|{v}):
                    return True
            return False
        count[0]+=1
        def fill(i,path,taken):
            count[1]+=1
            if i==len(t):
                return True
            lo = path[-1]+pos[i]-pos[i-1] if i else 1
            hi = min(len(x),path[-1]+gap+2,path[0]+span) if i else len(x)
            if i in chosen:
                j = chosen[i]
                return lo<=j<hi and fill(i+1,path+[j],taken)
            if chosen and any(j>=i and v-lo<pos[j]-pos[i] for j,v in chosen.items()):
                return False
            for j in range(lo,hi):
                if x[j] not in taken and fill(i+1,path+[j],taken|{x[j]}):
                    return True
            return False
        return fill(0,[],used)
    assert not visit(0,{},set())
    return count


def main():
    start = time.monotonic()
    xs = base.inputs()
    buf = io.StringIO()
    expected = tests(buf)
    orig = list(layouts({}))
    assert sorted(orig)==sorted((k,t,pos,m) for k,t,pos,m in variants() if sum(c in t[:m] for c in t[m:])>=4)
    packet(buf,0,xs,orig)
    for i in range(1,1000):
        packet(buf,i,null(xs,i),orig)
        packet(buf,1000+i,xs,list(layouts(wordmap(i))))
        packet(buf,2000+i,n24(xs,i),orig)
    print('packets',time.monotonic()-start,flush=True)
    raw = subprocess.check_output(['generated/work_W601/compact'],input=buf.getvalue(),text=True)
    scores,witness = {},[]
    for line in raw.splitlines():
        if line.startswith('w'):
            q,p,span,v,*path = map(int,line.split()[1:])
            k,t,pos,m = orig[q]
            x = xs[p]
            assert len(t)==len(path) and min(path)>=1 and base.pairs_ok(t,[x[j] for j in path])
            assert all(b-a>=pos[i+1]-pos[i] for i,(a,b) in enumerate(zip(path,path[1:])))
            assert v==(path[-1]-path[0]+1 if span else max(b-a-1 for a,b in zip(path,path[1:])))
            proof = independently_impossible(x,t,pos,v-1 if span else 999,999 if span else v-1)
            witness.append([k,t,base.names[p],span,v,path,proof])
        else:
            i,*r = map(int,line.split())
            if i<0:
                target = expected.pop(i)
                if isinstance(target,int):
                    assert r[1]==1 and r[2]<=target and r[3]<=1
                else:
                    assert r==target
            else:
                scores[i]=r
    assert not expected and len(scores)==2998
    print(scores[0],witness)
    assert scores[0][1]==1 and len(witness)==2
    for j in range(3):
        data = [scores[1000*j+i] for i in range(1,1000)]
        print(j,min(r[0] for r in data),max(r[0] for r in data),
              [sum((r[k]>=scores[0][k]) if k==1 else (r[k]<=scores[0][k]) for r in data) for k in (1,2,3)])
    (OUT/'compact.json').write_text(json.dumps(dict(witness=witness,scores=scores)))
    print('total',time.monotonic()-start)


if __name__=='__main__':
    main()
