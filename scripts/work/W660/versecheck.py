"""Resample within fixed runo side, letter length and word count."""
from source import *
from separators import execute
from replay import read,csv_rows
from anchor import common
import subprocess
B=Path('generated/work_W660')

def decode(words,p,s,m,X):
    pos=s;chosen=[];ignored=[]
    for j,w in enumerate(words):
        if j and m>>(j-1)&1:
            ignored.append(X[p][pos]);pos+=1
        chosen.extend(X[p][pos:pos+len(w)])
        pos+=len(w)
    assert pos<=len(X[p]) and len(chosen)==len(''.join(words))
    return chosen,ignored,pos

def read_anchor(lines,u,X):
    i,j,p,s,m,q,t,n=u
    (a,c),(b,d)=lines[i],lines[j]
    g,o,l=decode(a,p,s,m,X)
    h,r,z=decode(b,q,t,n,X)
    A,B=flags(a),flags(b)
    assert all(g[k]==h[v] for k,v in common(a,b) if A[k]==B[v])
    text=(A+B).upper()
    assert len(set(zip(g+h,text)))==len(set(g+h))
    return dict(zip(g+h,text)),o+r,l,z

def audit(lines,hits,X):
    h=Counter();e=[]
    for i,j,p,s,m,g,k,q,t,n,f,l in sorted(hits):
        seen,skip,end1,end2=read_anchor(lines,[i,j,p,s,m,q,t,n],X)
        assert p!=q and g>=end1 and f>=end2
        a,c=lines[i];b,d=lines[j]
        x,ex,_=decode(c,p,g,k,X);y,ey,_=decode(d,q,f,l,X)
        extra=bool((set(x)&set(y))-seen.keys())
        for sym,ch in zip(x+y,''.join(c+d)):
            assert seen.setdefault(sym,ch)==ch
        holes=skip+ex+ey
        gap=max(g-end1,f-end2)
        clean=set(holes).isdisjoint(seen)
        h['full']+=1
        h['extra']+=extra
        h['empty']+=not holes
        h['disjointNonempty']+=clean and bool(holes)
        h['literalNonempty']+=clean and len(set(holes))==1
        h['everyBoundary']+=len(holes)==len(a+c+b+d)-4
        e.append([i,j,p,s,m,g,k,q,t,n,f,l,g-end1,f-end2,len(holes),clean,len(set(holes)),extra,max(Counter(seen.values()).values())])
    return dict(summary=h,minGap=min(max(v[12:14]) for v in e),hits=e)

def run():
    t0=time.perf_counter()
    arms,lines,d,nxt=roster()
    ids=sorted(lines);by={i:k for k,i in enumerate(ids)}
    words={i:w for section in read(True) for i,w in section}
    assert words=={i:w for i,(_,w) in d.items()}
    X=csv_rows()
    assert X==list(map(list,physical()[0]))
    ps=sum(arms.values(),[])
    anchors=[];hits=set()
    exp=execute(lines,ps,physical()[0],hits,anchors)
    assert len(hits)==sum(v for z,v,w in exp['hist'])
    report=audit(lines,hits,X)
    print(report['summary'],report['minGap'],len(anchors),flush=True)
    vocab={c:k+1 for k,c in enumerate(sorted(set(''.join(''.join(w) for w in words.values()))))}
    pools=defaultdict(list)
    def group(i):
        w=words[i]
        return d[i][0]==4,len(w),len(''.join(w))
    for i in sorted(d):pools[group(i)].append(i)
    choices={i:pools[group(nxt[i])] for i in ids}
    report['singleton']=sum(len(s)==1 for s in choices.values())
    report['uniquePools']=len({group(nxt[i]) for i in ids})
    draws=[{i:nxt[i] for i in ids}]
    reject=0
    spelling={i:''.join(w) for i,w in words.items()}
    for k in range(1,1000):
        r=rng('verse',k)
        while True:
            sample={i:r.choice(choices[i]) for i in ids}
            if all(spelling[sample[i]]!=spelling[sample[j]] for i,j in ps):break
            reject+=1
        draws.append(sample)
    report['rejected']=reject
    used=sorted({v for sample in draws for v in sample.values()})
    num={v:i for i,v in enumerate(used)}
    def feed():
        for r in X:yield [len(r),*r]
        yield [len(anchors),len(used),len(ids),len(draws)]
        for row in anchors:
            i,j,p,s,m,q,t,n=row
            seen,_,a,b=read_anchor(lines,row,X)
            yield [by[i],by[j],p,q,a,b,*[vocab[seen[c]] if c in seen else 0 for c in range(83)]]
        for v in used:
            y=[len(words[v])]
            for w in words[v]:y.extend([len(w),*map(vocab.get,w)])
            yield y
        for sample in draws:yield [num[sample[i]] for i in ids]
    raw='\n'.join(' '.join(map(str,row)) for row in feed())+'\n'
    results=[list(map(int,row.split())) for row in subprocess.check_output([B/'verses'],input=raw.encode()).splitlines()]
    assert len(results)==1000
    for k in [0,1,999]:
        if k:
            trial={i:[lines[i][0],words[draws[k][i]]] for i in ids}
            hits=set()
            out=execute(trial,ps,physical()[0],hits)
            assert out['anchors']==len(anchors)
            y=audit(trial,hits,X) if hits else dict(summary=Counter())
        else:y=report
        assert results[k]==[len(hits),y['summary']['extra'],len({r[:2] for r in hits})]
    report['rows']=results
    report['tails']=[sum(r[k]>=results[0][k] for r in results)/1000 for k in [0,1]]
    report['seconds']=time.perf_counter()-t0
    print(results[:2],report['tails'],report['seconds'])
    save('versecheck',report)
if __name__=='__main__':run()
