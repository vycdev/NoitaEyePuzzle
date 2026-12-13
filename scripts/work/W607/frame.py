"""Frame-matched supplied-rule controls, including physically legal faults."""
from trial import src,rng,OUT,ABC,S,RULES,parse,emit,restore,sources
from audit import verify,cells,scatter,wire
import json,time
from collections import Counter

def legal(y):
    return not any(x==z for x,z in zip([66]+y,y))

def samples(rule,i,runs):
    g=rng('frame'+rule,i)
    for packet in range(1,101):
        Y=[]; T=[];log=[]
        for n in src.lens:
            for tries in range(1,10001):
                j=g.randrange(50)
                p=g.randrange(len(runs[j])-n+1)
                t=runs[j][p:p+n]
                y=emit(t,rule)
                if legal(y):break
            else:return None
            Y.append(y);T.append(t);log.append([j+1,p,tries])
        freq=Counter([66]+sum(Y,[]))
        if len(freq)<83:continue
        Z=[y[:] for y in Y]
        for z,info in zip(Z,log):
            candidates=[(k,w) for k,r in enumerate(z) if r<80 and freq[r]>=2
                        for w in range(80) if w!=r and cells[rule[0]][w][0]==cells[rule[0]][r][0]
                        and w!=(z[k-1] if k else 66) and w!=(z[k+1] if k+1<len(z) else 66)]
            if not candidates:break
            k,w=g.choice(candidates)
            freq[z[k]]-=1;freq[w]+=1;z[k]=w
            info.extend([k,w])
        else:
            assert len(set([66]+sum(Z,[])))==83 and all(map(legal,Z))
            return Y,Z,T,log,packet
    return None

if __name__=='__main__':
    tic=time.perf_counter()
    chart,_=src.eyes()
    base5=wire()[0]
    ms=src.corpus.load()
    F=sources()[0]['FI']
    controls=json.loads((OUT/'trial.json').read_text())['plants']
    result={}
    for rule in RULES:
        old=sum(legal(emit(F[j-1][p:p+n],rule)) for j,p,n,h in controls['FI'+rule])
        stats=[]
        for i in range(1,25):
            trial=samples(rule,i,F)
            if trial is None:continue
            Y,Z,T,log,attempts=trial
            lengths=[]
            for bad,packet in enumerate([Y,Z]):
                maximum=0
                for j,(s,y,t,record) in enumerate(zip(packet,Y,T,log)):
                    text,w=parse(s,rule)
                    text2,w2,canon=verify(s,*rule,True)
                    assert text==text2==t and w2['correct']==w['correct']
                    assert canon==y and (canon!=s)==bool(bad)
                    if bad:
                        assert w['first'][0][0]==w2['first'][0][0]==record[-2]
                    else:assert not w['first'] and not w2['first']
                    maximum=max(maximum,w2['longest'])
                    m=ms[src.corpus.NAMES[j]]
                    rows=restore(s,chart,m)
                    assert scatter(rows,base5,s)==0
                    assert (scatter(rows,base5,canon)>0)==bool(bad)
                    assert [z['value'] for z in src.corpus.triangles(rows)]==[m['values'][0],66]+[chart[r] for r in s]
                lengths.append(maximum)
            stats.append([attempts,*lengths,log,i])
        result[rule]=dict(old=old,packets=stats)
        if not stats:
            print(rule,old,'0/24',flush=True)
            continue
        print(rule,old,max(v[0] for v in stats),max(w[2] for v in stats for w in v[3]),
              sum(v[1]==v[2] for v in stats),[(min(v[j] for v in stats),max(v[j] for v in stats)) for j in (1,2)],flush=True)
    (OUT/'frame.json').write_text(json.dumps(result))
    print(time.perf_counter()-tic)
