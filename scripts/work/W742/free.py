"""Selector-independent test of fixed turns. Bitset joins with individual replay."""
from itertools import product
from collections import Counter,defaultdict
import random
from common import *
from assign import pop
raw=C.CDLL(str(TMP/'free.so'))
raw.reach.argtypes=[I,I,I,V,V,I,V,V,V,I]
raw.reach.restype=None


def reach(p,data,starts,alt=0):
    ans=C.create_string_buffer(len(starts))
    raw.reach(p.n,p.A,len(p.k),data,starts.buffer_info()[0],len(starts),p.k,p.y,ans,alt)
    return ans.raw


def build(p,data,i,t):
    # No assumption of equal or distinct offsets across panels.
    s=data[i:i+t]
    d={((p.k[z]+p.y[z]+(s[z-1] if z else 0))%p.n):x for z,x in enumerate(s)}
    return d,set(d.values())


def joint(left,right,cap,stats):
    if not left or not right:return 0,None
    rows=defaultdict(int);names=defaultdict(int)
    for j,(d,X) in enumerate(right.values()):
        mask=1<<j
        for b,x in d.items():
            rows[b]|=mask;names[b,x]|=mask
    hits=0;witness=None
    entries=list(right.items())
    mx=max(len(d) for d,X in right.values())
    start=(1<<len(entries))-1
    for i,(d,X) in left.items():
        valid=start
        for b,x in d.items():
            valid&=~(rows[b]^names[b,x])
            stats['intersections']+=1
            if not valid:break
        if not valid:continue
        if len(d)+mx-len(X)<=cap:
            hits+=pop(valid)
            if witness is None:witness=i,entries[(valid&-valid).bit_length()-1][0]
        else:
            while valid:
                j,(e,Y)=entries[(valid&-valid).bit_length()-1]
                stats['individual']+=1
                if stats['individual']>2000000:raise TimeoutError
                if len(d.keys()|e.keys())-len(X|Y)<=cap:
                    hits+=1;witness=i,j
                valid&=valid-1
    return hits,witness


def reverse_check(ps,src,ij,ts,st=None,gs=None):
    n,A=ps[0][:2];book=[None]*n
    for p,i,t in zip(ps,ij,ts):
        for x,a,b,q in p.head(t).events(src[i:i+t]):
            assert book[b] in (None,x)
            book[b]=x
    missing=list(set(range(A))-set(book))
    for j in range(n):
        if book[j] is None:book[j]=missing.pop() if missing else 0
    assert not missing
    for side,(p,i,t) in enumerate(zip(ps,ij,ts)):
        prior=st.initial_prev() if st else None
        for j,(x,a,b,q) in enumerate(p.head(t).events(src[i:i+t])):
            rotation=book[a:]+book[:a]
            copies=[h for h,r in enumerate(rotation) if r==x]
            ordinal=sum(book[(a+h)%n]==x for h in range((b-a)%n))
            y=copies[ordinal]
            assert y==p.y[j]
            if st:
                glyph=[v for v in st.B if v!=prior][y]
                assert glyph==gs[side][j]
                prior=glyph


def repeat_join(ps,src,local,ts):
    # Invert the index: conflicting *letters* for each right event,
    # unions on left rows, no bitwise complement of a right posting.
    patterns=[]
    for p,idx,t in zip(ps,local,ts):
        patterns.append([dict((b,x) for x,a,b,q in p.head(t).events(src[i:i+t])) for i in idx])
    no=defaultdict(lambda:defaultdict(int))
    cap=ps[0].n-ps[0].A
    for i,d in enumerate(patterns[0]):
        for key,x in d.items():no[key][x]|=1<<i
    def conflict(key,x):
        return sum(group for y,group in no[key].items() if x!=y)
    bad={(key,x):conflict(key,x) for key in no for x in range(ps[0].A)}
    ok=0;examined=0
    for e in patterns[1]:
        fail=0
        for key,v in e.items():fail|=bad.get((key,v),0)
        if sum(ts)-1<=cap:
            ok+=len(patterns[0])-pop(fail)
        else:
            keep=((1<<len(patterns[0]))-1)^fail
            while keep:
                d=patterns[0][(keep&-keep).bit_length()-1]
                both=d.copy();both.update(e)
                if len(both)-len(set(both.values()))<=cap:ok+=1
                keep&=keep-1;examined+=1
                if examined>2000000:raise TimeoutError
    return ok,examined


def compare(ps,src,starts,gs,st):
    lengths=[reach(p,src,starts) for p in ps]
    for g,p,lens in zip(gs,ps,lengths):
        assert reach(packet(st,g,True),src,starts,1)==lens
    top=[max(v) for v in lengths]
    counts=[];stats=Counter()
    for ts in [(24,20),(40,40),(64,64)]+[(t,t) for t in range(min(top),0,-1)]:
        keys=[[starts[i] for i,v in enumerate(lens) if v>=t] for lens,t in zip(lengths,ts)]
        if all(keys):
            bundle=[{i:build(p,src,i,t) for i in group} for p,group,t in zip(ps,keys,ts)]
            hits,ij=joint(*bundle,82-len(st.alpha),stats)
            check_ct,examined=repeat_join(ps,src,keys,ts)
            stats['replay_individual']+=examined
            assert hits==check_ct
            if ij:reverse_check(ps,src,ij,ts,st,gs)
        else:hits=0
        counts.append([*ts,*map(len,keys),hits])
        if len(counts)>3 and hits:break
    assert stats['replay_individual']<=2000000
    return dict(cell=label(st),top=top,tiers=counts,work=stats)


def toy():
    rng=random.Random(742);ct=0
    for n,A in [(4,2),(5,3),(6,3)]:
        books=[b for b in product(range(A),repeat=n) if len(set(b))==A]
        for j in range(80):
            t=4
            s=bytes(rng.randrange(A) for _ in range(12))
            starts=array.array('i',[0,4,8])
            key=bytes(rng.randrange(n) for _ in range(t))
            ps=[Packet(n,A,key,bytes(rng.randrange(n) for _ in range(t)),bytes((n+1)*t)) for _ in range(2)]
            hits=0;groups=[]
            for p in ps:
                lens=reach(p,s,starts)
                assert lens==reach(p,s,starts,1)
                groups.append([i for i,l in zip(starts,lens) if l==t])
            for i,j in product(starts,repeat=2):
                ev=ps[0].events(s[i:i+4])+ps[1].events(s[j:j+4])
                hits+=any(all(b[k]==x for x,a,k,q in ev) for b in books);ct+=1
            assert repeat_join(ps,s,groups,(4,4))[0]==hits
            rr,ij=joint(*[{i:build(p,s,i,t) for i in g} for p,g in zip(ps,groups)],n-A,Counter())
            assert rr==hits
            if ij:reverse_check(ps,s,ij,(4,4))
    return ct


def main():
    before=time.process_time();ct=toy()
    wires,_=inputs()
    rng=random.Random(742)
    rows=[]
    for st in settings():
        if st.sel!='key':continue
        src,starts,_=source(st.lang)
        idx=rng.sample(range(len(starts)),2)
        offsets=[starts[z] for z in idx]
        b=list(st.book);rng.shuffle(b);st.book=''.join(b)
        plant=[W.encode(st,''.join(st.alpha[x] for x in src[i:i+64])) for i in offsets]
        synthetic=compare([packet(st,g) for g in plant],src,array.array('i',offsets),plant,st)
        assert synthetic['tiers'][2][-1]>=1
        gs=[w[st.start:st.start+64] for w in wires]
        rows.append(compare([packet(st,g) for g in gs],src,starts,gs,st))
        if time.process_time()-before>1500:raise TimeoutError
    save('free.json',dict(tiny=ct,plants=len(rows),cells=rows,cpu=time.process_time()-before))
    for lang in W.LANGS:
        group=[r for r in rows if lang in r['cell']]
        print(lang,[sum(r['tiers'][j][-1] for r in group) for j in range(3)],
            Counter(r['tiers'][-1][0] for r in group),[max(r['top'][i] for r in group) for i in (0,1)])


if __name__=='__main__':main()
