"""Enumerate legal small groups for the two outstanding synthetic controls."""
import itertools, json, random, time, subprocess
from collections import Counter
from inputs import C, W, STOPS, OUT, GEN, save, CTRL
from controls import practice
from positive import audit

def generate(n,vis,samp,top):
    def bit(i):return 1<<i
    def members(mask):
        while mask:
            i=mask.bit_length()-1
            yield i
            mask^=1<<i
    def count(mask):return bin(mask).count('1')
    def arcs(e):
        v=[0]
        for j in range(1,n):v.append(v[-1]|bit((e-j)%n))
        return v
    masks=[arcs(e) for e in range(n)]
    def quota(m,s):
        return C.rnd(s,m) if samp=='R' else (m*s)//W.P
    for m in range(1,top+1):
        possible=0
        rules={}
        adj={}
        for e,row in enumerate(vis):
            cuts=sorted([(0,0),(n-1,m-1)]+[(y,quota(m,s)) for y,s in row])
            gaps=[]
            allowed=0
            for (p,a),(q,b) in zip(cuts,cuts[1:]):
                if not 0<=b-a<=q-p:break
                if b>a:
                    z=masks[e][q]^masks[e][p]
                    allowed|=z;gaps.append((z,b-a))
            else:
                possible|=bit(e);adj[e]=allowed;rules[e]=gaps
        for e in list(adj):
            adj[e]=sum(bit(j) for j in members(adj[e]&possible) if adj[j]&bit(e))
        def grow(take,candidates):
            need=m-count(take)
            if need<0 or count(candidates)<need:return
            forced=ban=0
            for i in members(take):
                for mask,k in rules[i]:
                    left=k-count(take&mask)
                    allowed=mask&candidates
                    if left<0 or left>need or left>count(allowed):return
                    if not left:ban|=allowed
                    elif left==count(allowed):forced|=allowed
            if not need:
                yield take
                return
            if forced&ban:return
            candidates&=~ban
            if count(candidates)<need:return
            if forced:
                j=forced.bit_length()-1
                yield from grow(take|bit(j),candidates&adj[j])
            else:
                j=candidates.bit_length()-1
                yield from grow(take|bit(j),candidates&adj[j])
                yield from grow(take,candidates^bit(j))
        for e in members(possible):
            yield from grow(bit(e),adj[e]&(bit(e)-1))

def cover(n,groups,G):
    # Cover each entry once. Recompute the maximum possible savings
    # after each choice using only the groups contained in the remainder.
    by=[[] for _ in range(n)]
    for g in groups:
        for i in range(n):
            if g>>i&1:by[i].append(g)
    calls=0
    def rec(rem,k):
        nonlocal calls
        calls+=1
        if not rem:return [] if not k else None
        if not k or bin(rem).count('1')<k:return None
        choices=None;bound=0
        for i in range(n):
            if rem>>i&1:
                avail=[g for g in by[i] if g&rem==g]
                if not avail:return None
                bound+=27720//bin(avail[-1]).count('1')
                if choices is None or len(avail)<len(choices):choices=avail
        if bound>k*27720:return None
        for g in reversed(choices):
            suffix=rec(rem^g,k-1)
            if suffix is not None:return [g]+suffix
    return rec((1<<n)-1,G),calls

def tiny():
    rng=random.Random('813/gap_cover')
    accepted=checks=0
    for n in range(4,9):
        for samp in 'RF':
            for j in range(25):
                vis=[[(rng.randrange(n),rng.randrange(1,W.P)) for _ in range(rng.randrange(5))] for e in range(n)]
                groups=list(generate(n,vis,samp,n))
                def valid(g):
                    for e in g:
                        for y,s in vis[e]:
                            q=C.rnd(s,len(g)) if samp=='R' else s*len(g)//W.P
                            if CTRL.arc_count(g,e-y,e,n)!=q:return False
                    return True
                exact=[mask for mask in range(1,1<<n) if valid({i for i in range(n) if mask>>i&1})]
                assert sorted(groups)==exact
                checks+=(1<<n)-1;accepted+=len(groups)
    return dict(subsets=checks,valid=accepted)

def check():
    start=time.process_time()
    control=tiny()
    reference=json.loads((OUT/'active0.json').read_text())['cells']
    lines=practice(return_inputs=True)
    proc=subprocess.Popen([GEN/'ordered','1','15'],text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    cells=[];proofs=[]
    for i,line in enumerate(lines):
        v=line.split()
        n,stop,samp,L,G=int(v[0]),int(v[1]),v[2],int(v[4]),int(v[6])
        offset=8;rows=[]
        for _ in range(9):
            k=int(v[offset]);rows.append(list(map(int,v[offset+1:offset+1+k])))
            offset+=k+1
        v_in=v[:offset];v_in[7]='3'
        proc.stdin.write(' '.join(v_in)+'\n');proc.stdin.flush()
        words=set()
        while True:
            x=proc.stdout.readline().split()
            if x[0]!='word':break
            words.add(tuple(map(int,x[1:])))
        assert x[0]==str(L) and int(x[2])==len(words)==reference[i][3]
        assert tuple(map(int,v[offset:offset+L])) in words
        assert proc.stdout.readline().split()[0]=='end'
        sec=float(proc.stdout.readline().split()[1])
        cells.append([i,len(words),sec])
        if i not in (14,18):continue
        w,=words
        vis=[[] for _ in range(n)]
        for row in rows:
            s=stop;b=0
            for t,y in enumerate(row):
                b=(b+w[t%L]+y)%n
                s=C.nxt(s)
                vis[b].append((y,s))
        groups=list(generate(n,vis,samp,12))
        sizes=Counter(bin(g).count('1') for g in groups)
        found,calls=cover(n,groups,G)
        assert found is not None
        book=[next(j for j,g in enumerate(found) if g>>e&1) for e in range(n)]
        verified=audit(rows,stop,samp,w,book,G)
        proofs.append(dict(i=i,groups=sizes,calls=calls,events=verified))
        print(proofs[-1],flush=True)
    proc.stdin.close()
    assert proc.wait()==0
    result=dict(tiny=control,rows=cells,proofs=proofs,native=sum(x[-1] for x in cells),
                python=time.process_time()-start)
    save('gap_cover',result)
    print(result['python'],result['native'],control)
if __name__=='__main__':check()
