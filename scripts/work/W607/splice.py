from trial import OUT,src,sources,emit,rng,restore,parse,ABC,S
from frame import legal
from audit import verify,scatter,cells,wire
from collections import Counter
import json,time

def minimum(F):
    spans=[]
    for j,t in enumerate(F):
        p=[i for i,c in enumerate(t) if c=='G']
        for left,right in zip(p,p[3:]):
            s=t[left:right+1]
            for i,n in enumerate(src.lens):
                if sum(c in ABC for c in s)<=n:
                    spans.append((max(0,len(s)-n),j,left,right+1,i))
    d=min(z[0] for z in spans)
    # Independent sliding count in letter-only coordinates, converted back to cells.
    v=[]
    for j,t in enumerate(F):
        at=[i for i,c in enumerate(t) if c.isalpha()]
        word=''.join(filter(str.isalpha,t))
        for a,c in enumerate(word):
            if c=='G':
                for i,n in enumerate(src.lens):
                    if word[a:a+n].count('G')>=4:
                        b=word.index('G',word.index('G',word.index('G',a+1)+1)+1)
                        v.append((max(0,at[b]-at[a]+1-n),j,at[a],at[b]+1,i))
    assert sorted(v)==sorted(spans)
    return [z for z in spans if z[0]==d]

def make(a,i,candidates):
    g=rng('splice'+a,i)
    rule=a+'C'
    sample=cover[rule]['selected']
    for attempt in range(1,4097):
        d,j,l,h,pos=g.choice(candidates)
        t=F[j][l:h]
        deleted=sorted(g.sample([k for k,c in enumerate(t) if c in S],d))
        edited=''.join(c for k,c in enumerate(t) if k not in deleted)
        assert len(edited)==src.lens[pos] and t.count('G')==edited.count('G')==4
        assert list(filter(str.isalpha,t))==list(filter(str.isalpha,edited))
        which=[i-1 if attempt==1 else g.randrange(24) for _ in range(9)]
        T=[]
        for k,r in enumerate(which):
            j0,p=sample[r][2+2*k:4+2*k]
            T.append(edited if k==pos else F[j0-1][p:p+src.lens[k]])
        Y=[emit(t,rule) for t in T]
        freq=Counter([66]+sum(Y,[]))
        if len(freq)!=83 or not all(map(legal,Y)):continue
        damage=[]
        for k,(y,t) in enumerate(zip(Y,T)):
            eligible=[(u,w) for u,r in enumerate(y) if r<80 and freq[r]>=2
                      for w in range(80) if w!=r and cells[a][w][0]==cells[a][r][0]
                      and w!=(y[u-1] if u else 66) and w!=(y[u+1] if u+1<len(y) else 66)]
            u,w=g.choice(eligible)
            z=y[:];z[u]=w
            freq[y[u]]-=1;freq[w]+=1
            assert legal(z)
            damage.append([u,w])
            for seq in [y,z]:
                text,st=parse(seq,rule)
                check,st2,canonical=verify(seq,a,'C',True)
                assert text==check==t and canonical==y
                if seq==y:assert not st['first'] and not st2['first']
                else: assert st['first'][0][0]==st2['first'][0][0]==u
                m=ms[src.corpus.NAMES[k]]
                rows=restore(seq,chart,m)
                assert scatter(rows,base5,seq)==0 and (scatter(rows,base5,canonical)>0)==(seq!=y)
                assert [z['value'] for z in src.corpus.triangles(rows)]==[m['values'][0],66]+[chart[r] for r in seq]
        assert len(freq)==83 and min(freq.values())>=1
        return dict(attempt=attempt,span=[j+1,l,h],deletions=deleted,other_packets=which,damage=damage)
    return None

if __name__=='__main__':
    tic=time.perf_counter()
    chart,_=src.eyes()
    base5=wire()[0]
    ms=src.corpus.load()
    F=sources()[0]['FI']
    cover=json.loads((OUT/'cover.json').read_text())
    candidates=minimum(F)
    assert all(z[-1]==4 for z in candidates)
    print(candidates)
    out={}
    for a in 'AB':
        out[a]=[make(a,i,candidates) for i in range(1,25)]
        print(a,Counter(t['attempt'] if t else None for t in out[a]))
    (OUT/'splice.json').write_text(json.dumps(out))
    print(time.perf_counter()-tic)
