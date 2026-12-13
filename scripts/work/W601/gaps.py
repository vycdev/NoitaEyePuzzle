"""Generate the complete gapped diagnostic and replay all four-hit Eye placements."""
import io,subprocess,time,json,functools
from collections import Counter
from signs import OUT,menu,base,rng,null,wordmap


def layouts(d=None):
    return [(key,t,spans) for key,t,spans in menu(d) if '#' not in t]


def write(buf,i,xs,patterns):
    print(i,len(xs),len(patterns),file=buf)
    for x in xs:
        print(len(x),*x,file=buf)
    for key,t,spans in patterns:
        print(key,t,len(spans)-1,*(b-a for a,b in spans[:-1]),file=buf)


def min_loss(t,y,m):
    # An error edge has to be covered by at least one masked training cell.
    edges = [0]*m
    forced = 0
    for i in range(len(t)):
        for j in range(i+1,len(t)):
            if (t[i]==t[j])!=(y[i]==y[j]):
                assert i<m
                if j>=m:
                    forced|=1<<i
                else:
                    edges[i]|=1<<j
                    edges[j]|=1<<i
    @functools.lru_cache(None)
    def cover(mask):
        candidates = [i for i in range(m) if (mask>>i)&1 and edges[i]&mask]
        if not candidates:
            return 0
        u = max(candidates,key=lambda i:bin(edges[i]&mask).count('1'))
        v = edges[u]&mask
        return min(1+cover(mask^(1<<u)),bin(v).count('1')+cover(mask^v))
    return bin(forced).count('1')+cover((1<<m)-1-forced)


def brute(xs,patterns):
    total,n,high,best = 0,0,0,99
    for key,t,spans in patterns:
        m = spans[-1][0]
        for x in xs:
            for i in range(m+1,len(x)-len(t)+m+1):
                tail = tuple(x[i:i+len(t)-m])
                if not base.pairs_ok(t[m:],tail):
                    continue
                want = [set(j for j in range(m) if t[j]==c) for c in t[m:]]
                def visit(path,j,lo,hits):
                    nonlocal total,n,high,best
                    if j==len(spans)-1:
                        total+=1
                        high = max(high,len(hits))
                        if len(hits)>=4:
                            n+=1
                            best = min(best,min_loss(t,path+tail,m))
                        return
                    a,b = spans[j]
                    for k in range(lo,i-m+a+1):
                        z = tuple(x[k:k+b-a])
                        add = {q for q,w in enumerate(want) if any(a<=l<b and x[k+l-a]==tail[q] for l in w)}
                        visit(path+z,j+1,k+b-a,hits|add)
                visit((),0,1,set())
    return [total,n,high,best]


def verify(row,xs):
    _,key,p,i,mask,kept,*path = row.split()
    i,p,mask = int(i),int(p),int(mask)
    path = list(map(int,path))+[i]
    _,t,spans = next(z for z in layouts() if z[0]==key)
    x = xs[p]
    m = spans[-1][0]
    assert path[0]>=1 and all(k+b-a<=l for k,(a,b),l in zip(path,spans,path[1:]))
    y = sum((tuple(x[k:k+b-a]) for k,(a,b) in zip(path,spans)),())
    assert len(kept)==m and len(y)==len(t)
    pred = [k for k in range(len(t)-m) if any(kept[h]=='1' and t[m+k]==t[h] for h in range(m))]
    assert len(pred)>=4 and mask==sum(1<<j for j in pred)
    selected = [k for k,c in enumerate(kept+'1'*(len(t)-m)) if c=='1']
    assert base.pairs_ok(''.join(t[k] for k in selected),[y[k] for k in selected])
    assert kept.count('0')==min_loss(t,y,m)
    return [key,base.names[p],path,pred,kept,kept.count('0')]


def run():
    start = time.monotonic()
    xs = base.inputs()
    buf = io.StringIO()
    write(buf,0,xs,layouts())
    for i in range(1,1000):
        write(buf,i,null(xs,i),layouts())
        write(buf,-i,xs,layouts(wordmap(i)))
    expected = {}
    for i,(key,t,spans) in enumerate(layouts(),1):
        r = rng('gapplant',i)
        z = r.sample([u for u in range(83) if u!=66],len(set(t))+4)
        mapping = dict(zip(dict.fromkeys(t),z))
        x = [66]
        for j,(a,b) in enumerate(spans):
            if j:
                x.extend(z[-j:])
            x.extend(mapping[c] for c in t[a:b])
        assert base.legal(x)
        write(buf,1000+i,[x],[(key,t,spans)])
        m = spans[-1][0]
        expected[1000+i]=sum(u in t[:m] for u in t[m:])
    for i in range(1,5):
        for j,y,patterns in [(1,null(xs,i),layouts()),(-1,xs,layouts(wordmap(i)))]:
            # Two cropped panels per replay.
            small = [y[i-1][:74],y[i][:48]]
            idx = j*(2000+i)
            write(buf,idx,small,patterns)
            expected[idx]=brute(small,patterns)
    raw = subprocess.check_output(['generated/work_W601/gaps'],input=buf.getvalue(),text=True)
    records,results = [],{}
    for line in raw.splitlines():
        if line.startswith('row'):
            records.append(verify(line,xs))
        else:
            _,i,*values = line.split()
            results[int(i)] = list(map(int,values))
    for k,target in expected.items():
        v = results.pop(k)
        if isinstance(target,list):
            assert v==target
        else:
            assert v[2]==target and (v[3]==0)==(target>=4)
    assert len(results)==1999
    ref = results[0]
    prior = json.loads((OUT/'ending.json').read_text())['free']
    hist = Counter()
    for z in prior:
        hist.update(z[3])
    assert ref[0]==sum(hist.values()) and ref[1]==sum(v for k,v in hist.items() if int(k)>=4)==len(records)
    assert ref[2]==max(map(int,hist))
    print(ref,Counter(z[-1] for z in records))
    for j in [1,-1]:
        draws = [results[i*j] for i in range(1,1000)]
        print(j,sum(v[1]>0 for v in draws),sum(v[1]>=ref[1] for v in draws),
              sum(v[3]<=ref[3] for v in draws),Counter(v[2] for v in draws))
    (OUT/'gaps.json').write_text(json.dumps(dict(records=records,results=results)))
    print('elapsed',time.monotonic()-start)


if __name__=='__main__':
    run()
