from trial import src,rng,OUT,ABC,S,RULES,parse,emit,restore,sources
from audit import verify,cells,scatter,wire
from frame import legal
import json,time,subprocess
from collections import Counter
def replay(rule,F,sample,i):
    g=rng('damage'+rule,i)
    Y=[];T=[]
    for n,j,p in zip(src.lens,sample[2::2],sample[3::2]):
        t=F[j-1][p:p+n]
        y=emit(t,rule)
        assert len(y)==n and legal(y)
        Y.append(y);T.append(t)
    freq=Counter([66]+sum(Y,[]))
    assert len(freq)==sample[1]
    faults=[]
    for j,(y,t) in enumerate(zip(Y,T)):
        candidates=[(k,w) for k,r in enumerate(y) if r<80 and freq[r]>=2
                    for w in range(80) if w!=r and freq[w] and cells[rule[0]][w][0]==cells[rule[0]][r][0]
                    and w!=(y[k-1] if k else 66) and w!=(y[k+1] if k+1<len(y) else 66)]
        h,w=g.choice(candidates)
        freq[y[h]]-=1;freq[w]+=1
        z=y[:];z[h]=w
        assert legal(z)
        faults.append([h,w])
        for seq in [y,z]:
            text,b=parse(seq,rule)
            text2,c,inv=verify(seq,*rule,True)
            assert text==text2==t and inv==y
            assert b['correct']==c['correct'] and bool(c['first'])==(seq!=y)
            if seq!=y:assert c['first'][0][0]==b['first'][0][0]==h
            m=ms[src.corpus.NAMES[j]]
            rows=restore(seq,chart,m)
            assert scatter(rows,base5,seq)==0
            assert (scatter(rows,base5,inv)>0)==(seq!=y)
            assert [v['value'] for v in src.corpus.triangles(rows)]==[m['values'][0],66]+[chart[r] for r in seq]
    assert min(freq.values())>=1
    return faults
if __name__=='__main__':
    tic=time.perf_counter()
    chart,_=src.eyes()
    base5=wire()[0]
    ms=src.corpus.load()
    F=sources()[0]['FI']
    data=[' '.join([str(len(t))]+[str((ABC+S).index(c)) for c in t]) for t in F]
    data.append(' '.join(map(str,src.lens)))
    data.extend(str(rng('cover'+r,i).getrandbits(64)) for r in RULES for i in range(1,25))
    lines=iter(subprocess.check_output(['generated/work_W607/cover'],input='\n'.join(data),text=True).splitlines())
    result={}
    for rule in RULES:
        rows=[list(map(int,next(lines).split())) for _ in src.lens]
        assert all(w[0]==sum(len(t)-n+1 for t in F) and sum(w[3:86])==w[0]*n for w,n in zip(rows,src.lens))
        missing=[[i for i in range(83) if i!=66 and not any(w[start+i] for w in rows)] for start in [3,86]]
        samples=[list(map(int,next(lines).split())) for _ in range(24)]
        print(rule,sum(w[0] for w in rows),sum(w[1] for w in rows),missing,Counter(w[1] for w in samples),flush=True)
        faults=[replay(rule,F,w,i) for i,w in enumerate(samples,1)]
        result[rule]=dict(windows=rows,missing=missing,selected=samples,damage=faults)
    (OUT/'cover.json').write_text(json.dumps(result))
    print(time.perf_counter()-tic)
