"""Rebuild sources, shuffle positions, recount by Python sets, replay greedy assignments by count buckets."""
from common import rep as w, lit, TMP, OUT, CELLS
from collections import Counter,defaultdict,deque
from random import Random
import hashlib,json,time,sys

def rebuild(tag,i,books):
    def rng(s): return Random(w.seed(tag+'-'+s,i))
    (poems,sizes),(rows,vocab,starts)=books
    tokens=rng('tokens').sample(vocab,len(vocab))
    inv={v:k for k,v in enumerate(tokens)}
    original=None
    outputs=[]
    for z in 'ABCDE':
        seedside='B' if z=='C' else z
        p=rng(seedside)
        start=0 if z in 'AD' else 17
        indices=p.sample(list(range(start,start+17)),9)
        gen=rng('emit'+z)
        names=rng('new' if z=='C' else 'key').sample(range(83),83)[::-1]
        pools={}
        for letter,n in sizes.items():
            pools[letter]=names[:n]
            del names[:n]
        if z=='A':
            original={a:c for c,g in pools.items() for a in g}
        wire=[]
        for k,n in zip(indices,w.L):
            body=[66]
            if z in 'DE':
                valid=[a for a in starts[k,n-1] if inv[rows[k][a]]!=66]
                pos=valid[p.randrange(len(valid))]
                body.extend(inv[c] for c in rows[k][pos:pos+n-1])
            else:
                text=poems[16+k]
                pos=p.randint(0,len(text)-n+1)
                if tag.endswith('cycle'):
                    wheels={}
                    for c,g in pools.items():
                        v=deque(g)
                        v.rotate(-gen.randint(0,len(g)-1))
                        wheels[c]=v
                for c in text[pos:pos+n-1]:
                    if tag.endswith('cycle'):
                        v=wheels[c]
                        if v[0]==body[-1]: v.rotate(-1)
                        body.append(v[0])
                        v.rotate(-1)
                    else:
                        options=pools[c][:]
                        if body[-1] in options: options.remove(body[-1])
                        body.append(options[gen.randrange(len(options))])
            assert len(body)==n and all(a!=b for a,b in zip(body,body[1:]))
            wire.extend(body)
        outputs.append(bytes(wire))
    return ''.join(original[j] for j in w.K),outputs

def replay_matches(key,c,r,top=34):
    groups=defaultdict(set)
    for (a,b),val in zip(w.PAIRS,r):
        if key[a]!=key[b]:
            groups[min(c[a],c[b]),max(c[a],c[b])].add((val,a,b))
    ans=[]
    for neg,a,b in sorted((-val,*pair) for pair,val in zip(w.PAIRS,r))[:top]:
        if key[a]!=key[b]: continue
        x,y=sorted([c[a],c[b]])
        dist={g:sum(abs(u-v) for u,v in zip(g,(x,y))) for g,s in groups.items() if s}
        best=min(dist.values())
        _,u,v,value,g=min((abs(val+neg),u,v,val,g) for g,d in dist.items()
                          if d==best for val,u,v in groups[g])
        groups[g].remove((value,u,v))
        ans.append((w.PAIRS.index((a,b)),w.PAIRS.index((u,v))))
    return ans

def check(tag,books):
    tic=time.monotonic()
    rows=json.loads((OUT/(tag+'.json')).read_text())['rows']
    assert len(rows)==64
    free=set(q for pair in w.edges for q in pair)
    # Isolated free cells contribute to counts even when absent from all edges.
    for p,s in enumerate(w.SPANS):
        for a,b in s:
            if b-a==1: free.add(sum(w.L[:p])+a)
    assert len(free)==448
    nm=0
    for i,line in enumerate((TMP/(tag+'.jsonl')).open()):
        key,vec=json.loads(line)
        test,wires=rebuild(tag,i,books)
        assert test==key and hashlib.sha256(b''.join(wires)).hexdigest()==rows[i]['digest']
        for z,wire in zip('ABCDE',wires):
            freq=Counter(wire[q] for q in free)
            assert [freq[j] for j in w.K]==vec[z][0]
            vals=w.score(wire)
            totals=map(sum,zip(*(w.score(x) for x in w.draws(wire,tag+'-M'+z,i))))
            assert [199*v-s for v,s in zip(vals,totals)]==vec[z][1]
        for z,held in [('A','BC'),('D','E')]:
            c,r=vec[z]
            chosen=replay_matches(key,c,r)
            assert chosen==[tuple(x[:2]) for x in rows[i][z]]
            for (p,q),rec in zip(chosen,rows[i][z]):
                a,b=w.PAIRS[p]
                u,v=w.PAIRS[q]
                assert rec[2:]==[key[b],''.join(sorted(key[v]+key[u]))]+sorted([c[a],c[b]])+sorted([c[u],c[v]])+[
                    vec[h][1][idx] for h in z+held for idx in (p,q)]
                nm+=1
        if i%16==15: print(tag,i+1,time.monotonic()-tic,flush=True)
    assert i==63
    (OUT/('check-'+tag+'.json')).write_text(json.dumps(dict(seconds=time.monotonic()-tic,
        packets=320,graphs=64000,assignments=nm))+'\n')

if __name__=='__main__':
    for lang in sys.argv[1:]:
        books=w.corpus(lang),lit.dictionary(lang)
        for tag in CELLS:
            if tag.startswith(lang): check(tag,books)
